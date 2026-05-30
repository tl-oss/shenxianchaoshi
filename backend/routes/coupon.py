from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from datetime import datetime, timedelta
from models import Coupon, UserCoupon, User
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
    customer_required,
    transactional
)
from utils.helpers import (
    get_pagination_params,
    get_sort_params,
    format_decimal
)


class CouponListResource(Resource):
    @admin_required
    def get(self):
        page, per_page = get_pagination_params()

        keyword = request.args.get('keyword', '').strip()
        type = request.args.get('type', type=int)
        status = request.args.get('status', type=int)

        query = Coupon.query

        if keyword:
            query = query.filter(Coupon.name.like(f'%{keyword}%'))

        if type is not None:
            query = query.filter_by(type=type)

        if status is not None:
            query = query.filter_by(status=status)

        query = query.order_by(Coupon.id.desc())

        total = query.count()
        coupons = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [c.to_dict() for c in coupons],
            page, per_page, total
        )

    @admin_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}

        name = data.get('name', '').strip()
        code = data.get('code', '').strip().upper()
        type = data.get('type', type=int)
        value = data.get('value', type=float)
        min_amount = data.get('min_amount', 0, type=float)
        total_count = data.get('total_count', 0, type=int)
        start_time = data.get('start_time', '').strip()
        end_time = data.get('end_time', '').strip()
        user_level = data.get('user_level', 1, type=int)
        description = data.get('description', '').strip()

        if not name or not code or not type or value is None:
            return error_response('参数不完整', code=ErrorCode.PARAM_ERROR)

        if type not in [1, 2, 3]:
            return error_response('优惠券类型不正确', code=ErrorCode.PARAM_ERROR)

        existing = Coupon.query.filter_by(code=code).first()
        if existing:
            return error_response('优惠券码已存在', code=ErrorCode.PARAM_ERROR)

        coupon = Coupon(
            name=name,
            code=code,
            type=type,
            value=value,
            min_amount=min_amount,
            total_count=total_count,
            start_time=start_time,
            end_time=end_time,
            user_level=user_level,
            description=description
        )
        db.session.add(coupon)

        return success_response(coupon.to_dict(), '优惠券创建成功')


class CouponResource(Resource):
    @admin_required
    def get(self, id):
        coupon = Coupon.query.get(id)
        if not coupon:
            return error_response('优惠券不存在', code=ErrorCode.COUPON_NOT_FOUND)

        return success_response(coupon.to_dict())

    @admin_required
    @transactional
    def put(self, id):
        coupon = Coupon.query.get(id)
        if not coupon:
            return error_response('优惠券不存在', code=ErrorCode.COUPON_NOT_FOUND)

        data = request.get_json(silent=True) or {}

        if 'name' in data:
            coupon.name = data['name'].strip()
        if 'value' in data:
            coupon.value = data['value']
        if 'min_amount' in data:
            coupon.min_amount = data['min_amount']
        if 'total_count' in data:
            coupon.total_count = data['total_count']
        if 'start_time' in data:
            coupon.start_time = data['start_time']
        if 'end_time' in data:
            coupon.end_time = data['end_time']
        if 'user_level' in data:
            coupon.user_level = data['user_level']
        if 'description' in data:
            coupon.description = data['description']
        if 'status' in data:
            coupon.status = data['status']

        return success_response(coupon.to_dict(), '优惠券更新成功')

    @admin_required
    @transactional
    def delete(self, id):
        coupon = Coupon.query.get(id)
        if not coupon:
            return error_response('优惠券不存在', code=ErrorCode.COUPON_NOT_FOUND)

        db.session.delete(coupon)
        return success_response(None, '优惠券删除成功')


class CouponReceiveResource(Resource):
    @customer_required
    @transactional
    def post(self, id):
        coupon = Coupon.query.get(id)
        if not coupon:
            return error_response('优惠券不存在', code=ErrorCode.COUPON_NOT_FOUND)

        if coupon.status != 1:
            return error_response('优惠券已禁用', code=ErrorCode.COUPON_NOT_AVAILABLE)

        if coupon.used_count >= coupon.total_count and coupon.total_count > 0:
            return error_response('优惠券已领完', code=ErrorCode.COUPON_NOT_AVAILABLE)

        current_user = get_current_user()
        now = datetime.now()

        if coupon.start_time and now < datetime.strptime(coupon.start_time, '%Y-%m-%d %H:%M:%S'):
            return error_response('优惠券尚未开始领取', code=ErrorCode.COUPON_NOT_AVAILABLE)

        if coupon.end_time and now > datetime.strptime(coupon.end_time, '%Y-%m-%d %H:%M:%S'):
            return error_response('优惠券已过期', code=ErrorCode.COUPON_EXPIRED)

        existing = UserCoupon.query.filter_by(
            user_id=current_user.id,
            coupon_id=id,
            status=1
        ).first()
        if existing:
            return error_response('您已领取过该优惠券', code=ErrorCode.COUPON_USED)

        user_coupon = UserCoupon(
            user_id=current_user.id,
            coupon_id=id,
            expire_time=coupon.end_time or (now + timedelta(days=30))
        )
        db.session.add(user_coupon)

        coupon.used_count += 1

        return success_response(user_coupon.to_dict(), '领取成功')


class CouponMyResource(Resource):
    @customer_required
    def get(self):
        page, per_page = get_pagination_params()
        status = request.args.get('status', type=int)

        current_user = get_current_user()
        query = UserCoupon.query.filter_by(user_id=current_user.id)

        if status is not None:
            query = query.filter_by(status=status)

        query = query.order_by(UserCoupon.id.desc())

        total = query.count()
        user_coupons = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [uc.to_dict(include_coupon=True) for uc in user_coupons],
            page, per_page, total
        )


class CouponAvailableResource(Resource):
    @login_required
    def get(self):
        now = datetime.now()
        query = Coupon.query.filter(
            Coupon.status == 1,
            Coupon.start_time <= now,
            Coupon.end_time >= now,
            Coupon.used_count < Coupon.total_count
        )

        coupons = query.order_by(Coupon.id.desc()).limit(10).all()

        return success_response([c.to_dict() for c in coupons])
