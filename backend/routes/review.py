from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from models import Review, Order, OrderItem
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
    merchant_required,
    transactional
)
from utils.helpers import get_pagination_params


class ReviewListResource(Resource):
    @login_required
    def get(self):
        page, per_page = get_pagination_params()

        product_id = request.args.get('product_id', type=int)
        rating = request.args.get('rating', type=int)

        query = Review.query.filter_by(status=1)

        if product_id:
            query = query.filter_by(product_id=product_id)

        if rating:
            query = query.filter_by(rating=rating)

        query = query.order_by(Review.id.desc())

        total = query.count()
        reviews = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [r.to_dict() for r in reviews],
            page, per_page, total
        )

    @customer_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}

        order_id = data.get('order_id', type=int)
        order_item_id = data.get('order_item_id', type=int)
        product_id = data.get('product_id', type=int)
        rating = data.get('rating', type=int)
        content = data.get('content', '').strip()
        images = data.get('images', '')
        is_anonymous = data.get('is_anonymous', 0, type=int)

        if not order_id or not order_item_id or not product_id or not rating:
            return error_response('参数不完整', code=ErrorCode.PARAM_ERROR)

        if rating < 1 or rating > 5:
            return error_response('评分必须在1-5之间', code=ErrorCode.PARAM_ERROR)

        current_user = get_current_user()

        order = Order.query.get(order_id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if order.user_id != current_user.id:
            return error_response('只能评价自己的订单', code=ErrorCode.PERMISSION_DENIED)

        existing = Review.query.filter_by(
            order_id=order_id,
            order_item_id=order_item_id,
            user_id=current_user.id
        ).first()
        if existing:
            return error_response('已评价过该商品', code=ErrorCode.PARAM_ERROR)

        review = Review(
            order_id=order_id,
            order_item_id=order_item_id,
            product_id=product_id,
            user_id=current_user.id,
            rating=rating,
            content=content,
            images=images,
            is_anonymous=is_anonymous
        )
        db.session.add(review)

        return success_response(review.to_dict(), '评价成功')


class ReviewResource(Resource):
    @login_required
    def get(self, id):
        review = Review.query.get(id)
        if not review:
            return error_response('评价不存在', code=ErrorCode.NOT_FOUND)

        return success_response(review.to_dict())

    @customer_required
    @transactional
    def delete(self, id):
        review = Review.query.get(id)
        if not review:
            return error_response('评价不存在', code=ErrorCode.NOT_FOUND)

        current_user = get_current_user()
        if review.user_id != current_user.id:
            return error_response('只能删除自己的评价', code=ErrorCode.PERMISSION_DENIED)

        review.status = 0
        return success_response(None, '删除成功')


class ReviewReplyResource(Resource):
    @merchant_required
    @transactional
    def post(self, id):
        review = Review.query.get(id)
        if not review:
            return error_response('评价不存在', code=ErrorCode.NOT_FOUND)

        data = request.get_json(silent=True) or {}
        reply = data.get('reply', '').strip()

        if not reply:
            return error_response('回复内容不能为空', code=ErrorCode.PARAM_ERROR)

        review.merchant_reply = reply
        return success_response(review.to_dict(), '回复成功')
