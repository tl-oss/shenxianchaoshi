from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from datetime import datetime, timedelta
from models import Delivery, Order
from extensions import db
from utils.response import (
    success_response,
    error_response,
    ErrorCode,
    paginate_response
)
from utils.decorators import (
    login_required,
    admin_required,
    delivery_required,
    transactional
)
from utils.helpers import (
    get_pagination_params,
    get_sort_params,
    generate_delivery_no
)


class DeliveryListResource(Resource):
    @login_required
    def get(self):
        page, per_page = get_pagination_params()
        sort, order = get_sort_params(default_sort='id', default_order='desc')

        status = request.args.get('status', type=int)
        delivery_person_id = request.args.get('delivery_person_id', type=int)

        query = Delivery.query

        if status is not None:
            query = query.filter_by(status=status)

        if delivery_person_id:
            query = query.filter_by(delivery_person_id=delivery_person_id)

        if hasattr(Delivery, sort):
            sort_column = getattr(Delivery, sort)
            if order == 'desc':
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(Delivery.id.desc())

        total = query.count()
        deliveries = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [d.to_dict(include_order=True) for d in deliveries],
            page, per_page, total
        )


class DeliveryResource(Resource):
    @login_required
    def get(self, id):
        delivery = Delivery.query.get(id)
        if not delivery:
            return error_response('配送记录不存在', code=ErrorCode.DELIVERY_NOT_FOUND)

        return success_response(delivery.to_dict(include_order=True))


class DeliveryAcceptResource(Resource):
    @delivery_required
    @transactional
    def post(self, id):
        delivery = Delivery.query.get(id)
        if not delivery:
            return error_response('配送记录不存在', code=ErrorCode.DELIVERY_NOT_FOUND)

        if delivery.status != 1:
            return error_response('该配送单状态不允许接单', code=ErrorCode.DELIVERY_STATUS_ERROR)

        current_user = get_current_user()
        delivery.delivery_person_id = current_user.id
        delivery.status = 2
        delivery.pickup_time = datetime.now()
        delivery.estimated_time = datetime.now() + timedelta(hours=1)

        order = Order.query.get(delivery.order_id)
        if order:
            order.status = 3

        return success_response(delivery.to_dict(), '接单成功')


class DeliveryPickupResource(Resource):
    @delivery_required
    @transactional
    def post(self, id):
        delivery = Delivery.query.get(id)
        if not delivery:
            return error_response('配送记录不存在', code=ErrorCode.DELIVERY_NOT_FOUND)

        if delivery.status != 2:
            return error_response('该配送单状态不允许取货', code=ErrorCode.DELIVERY_STATUS_ERROR)

        current_user = get_current_user()
        if delivery.delivery_person_id != current_user.id:
            return error_response('只有接单人可以操作', code=ErrorCode.PERMISSION_DENIED)

        delivery.status = 3
        delivery.pickup_time = datetime.now()

        return success_response(delivery.to_dict(), '已取货，开始配送')


class DeliveryCompleteResource(Resource):
    @delivery_required
    @transactional
    def post(self, id):
        delivery = Delivery.query.get(id)
        if not delivery:
            return error_response('配送记录不存在', code=ErrorCode.DELIVERY_NOT_FOUND)

        if delivery.status != 3:
            return error_response('该配送单状态不允许完成', code=ErrorCode.DELIVERY_STATUS_ERROR)

        current_user = get_current_user()
        if delivery.delivery_person_id != current_user.id:
            return error_response('只有接单人可以操作', code=ErrorCode.PERMISSION_DENIED)

        delivery.status = 4
        delivery.delivery_time = datetime.now()

        order = Order.query.get(delivery.order_id)
        if order:
            order.status = 4

        return success_response(delivery.to_dict(), '配送完成')


class DeliveryLocationResource(Resource):
    @delivery_required
    @transactional
    def post(self, id):
        data = request.get_json(silent=True) or {}

        delivery = Delivery.query.get(id)
        if not delivery:
            return error_response('配送记录不存在', code=ErrorCode.DELIVERY_NOT_FOUND)

        current_user = get_current_user()
        if delivery.delivery_person_id != current_user.id:
            return error_response('只有接单人可以操作', code=ErrorCode.PERMISSION_DENIED)

        location = data.get('location', '').strip()
        if location:
            delivery.current_location = location

        return success_response(delivery.to_dict(), '位置更新成功')


class DeliveryMineResource(Resource):
    @delivery_required
    def get(self):
        page, per_page = get_pagination_params()
        status = request.args.get('status', type=int)

        current_user = get_current_user()
        query = Delivery.query.filter_by(delivery_person_id=current_user.id)

        if status is not None:
            query = query.filter_by(status=status)

        query = query.order_by(Delivery.id.desc())

        total = query.count()
        deliveries = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [d.to_dict(include_order=True) for d in deliveries],
            page, per_page, total
        )


class DeliveryStatisticsResource(Resource):
    @delivery_required
    def get(self):
        current_user = get_current_user()

        today = datetime.now().date()
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        stats = {
            'today_deliveries': 0,
            'week_deliveries': 0,
            'month_deliveries': 0,
            'total_deliveries': 0,
            'today_earnings': 0,
            'total_earnings': 0,
            'pending_count': 0,
            'completed_count': 0
        }

        deliveries = Delivery.query.filter_by(delivery_person_id=current_user.id).all()

        for d in deliveries:
            stats['total_deliveries'] += 1
            if d.delivery_time:
                delivery_date = d.delivery_time.date()
                stats['total_earnings'] += float(d.delivery_fee or 0)

                if delivery_date == today:
                    stats['today_deliveries'] += 1
                    stats['today_earnings'] += float(d.delivery_fee or 0)
                if delivery_date >= week_ago:
                    stats['week_deliveries'] += 1
                if delivery_date >= month_ago:
                    stats['month_deliveries'] += 1

            if d.status == 4:
                stats['completed_count'] += 1
            elif d.status in [1, 2, 3]:
                stats['pending_count'] += 1

        return success_response(stats)
