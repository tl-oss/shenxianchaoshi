from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from datetime import datetime, timedelta
from models import User, PointsLog, Order
from extensions import db
from utils.response import (
    success_response,
    error_response,
    ErrorCode,
    paginate_response
)
from utils.decorators import (
    login_required,
    customer_required,
    transactional
)
from utils.helpers import (
    get_pagination_params,
    get_sort_params,
    format_decimal
)


class MemberInfoResource(Resource):
    @login_required
    def get(self):
        current_user = get_current_user()
        return success_response(current_user.to_member_dict())


class MemberPointsResource(Resource):
    @customer_required
    def get(self):
        page, per_page = get_pagination_params()
        type = request.args.get('type', type=int)

        current_user = get_current_user()
        query = PointsLog.query.filter_by(user_id=current_user.id)

        if type is not None:
            query = query.filter_by(type=type)

        query = query.order_by(PointsLog.id.desc())

        total = query.count()
        logs = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [log.to_dict() for log in logs],
            page, per_page, total
        )


class MemberBalanceResource(Resource):
    @customer_required
    def get(self):
        current_user = get_current_user()
        return success_response({
            'balance': format_decimal(current_user.balance),
            'points': current_user.points,
            'level': current_user.level,
            'level_name': current_user.get_level_name()
        })


class MemberRechargeResource(Resource):
    @customer_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}
        amount = data.get('amount', type=float)

        if not amount or amount <= 0:
            return error_response('充值金额必须大于0', code=ErrorCode.PARAM_ERROR)

        if amount > 10000:
            return error_response('单次充值不能超过10000元', code=ErrorCode.PARAM_ERROR)

        current_user = get_current_user()
        current_user.balance = format_decimal(float(current_user.balance) + amount)

        return success_response({
            'amount': amount,
            'balance': format_decimal(current_user.balance)
        }, '充值成功')


class MemberConsumptionResource(Resource):
    @customer_required
    def get(self):
        page, per_page = get_pagination_params()

        current_user = get_current_user()
        query = Order.query.filter_by(user_id=current_user.id, payment_status=1)
        query = query.order_by(Order.id.desc())

        total = query.count()
        orders = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [{
                'order_no': o.order_no,
                'total_amount': float(o.total_amount),
                'actual_amount': float(o.actual_amount),
                'status': o.status,
                'payment_time': o.payment_time.strftime('%Y-%m-%d %H:%M:%S') if o.payment_time else ''
            } for o in orders],
            page, per_page, total
        )


class MemberLevelResource(Resource):
    @login_required
    def get(self):
        levels = [
            {'level': 1, 'name': '普通会员', 'min_points': 0, 'discount': 1.0},
            {'level': 2, 'name': '白银会员', 'min_points': 1000, 'discount': 0.95},
            {'level': 3, 'name': '黄金会员', 'min_points': 5000, 'discount': 0.9},
            {'level': 4, 'name': '钻石会员', 'min_points': 10000, 'discount': 0.85}
        ]

        current_user = get_current_user()
        current_level = None
        next_level = None

        for i, level in enumerate(levels):
            if current_user.points >= level['min_points']:
                current_level = level
                if i < len(levels) - 1:
                    next_level = levels[i + 1]
            else:
                break

        return success_response({
            'levels': levels,
            'current_level': current_level,
            'next_level': next_level,
            'user_points': current_user.points,
            'points_to_next': (next_level['min_points'] - current_user.points) if next_level else 0
        })
