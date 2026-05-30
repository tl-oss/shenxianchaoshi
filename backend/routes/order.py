from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from datetime import datetime
from models import Order, OrderItem, Cart, Product, UserCoupon, Coupon, Review, Delivery
from extensions import db
from utils.response import (
    success_response,
    error_response,
    ErrorCode,
    paginate_response,
    created_response
)
from utils.decorators import (
    login_required,
    admin_required,
    merchant_required,
    transactional
)
from utils.helpers import (
    get_pagination_params,
    generate_order_no,
    calculate_points,
    calculate_coupon_discount,
    calculate_delivery_fee
)


class OrderListResource(Resource):
    @login_required
    def get(self):
        current_user = get_current_user()
        page, per_page = get_pagination_params()
        status = request.args.get('status', type=int)

        query = Order.query
        if current_user.has_role('customer'):
            query = query.filter_by(user_id=current_user.id)
        elif current_user.has_role('merchant'):
            query = query.filter_by(merchant_id=current_user.id)

        if status is not None:
            query = query.filter_by(status=status)

        total = query.count()
        orders = query.order_by(Order.created_at.desc()) \
            .offset((page - 1) * per_page) \
            .limit(per_page) \
            .all()

        return paginate_response(
            [o.to_dict() for o in orders],
            page, per_page, total
        )


class OrderResource(Resource):
    @login_required
    def get(self, id):
        current_user = get_current_user()
        order = Order.query.get(id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if current_user.has_role('customer') and order.user_id != current_user.id:
            return error_response('无权限查看此订单', code=ErrorCode.PERMISSION_DENIED)
        if current_user.has_role('merchant') and order.merchant_id != current_user.id:
            return error_response('无权限查看此订单', code=ErrorCode.PERMISSION_DENIED)

        return success_response(order.to_dict())

    @login_required
    @transactional
    def post(self):
        current_user = get_current_user()
        data = request.get_json(silent=True) or {}

        cart_ids = data.get('cart_ids', [])
        receiver_name = data.get('receiver_name', '').strip()
        receiver_phone = data.get('receiver_phone', '').strip()
        receiver_address = data.get('receiver_address', '').strip()
        coupon_id = data.get('coupon_id', type=int)
        points_used = data.get('points_used', 0, type=int)
        remark = data.get('remark', '').strip()
        payment_method = data.get('payment_method', 'wechat').strip()

        if not receiver_name or not receiver_phone or not receiver_address:
            return error_response('收货信息不能为空', code=ErrorCode.PARAM_ERROR)

        query = Cart.query.filter_by(user_id=current_user.id, selected=1)
        if cart_ids:
            query = query.filter(Cart.id.in_(cart_ids))

        carts = query.all()
        if not carts:
            return error_response('请选择要结算的商品', code=ErrorCode.CART_EMPTY)

        order_items = []
        total_amount = 0.00
        merchant_id = None

        for cart in carts:
            if not cart.product or cart.product.status != 1:
                return error_response(f'商品{cart.product.name if cart.product else ""}已下架', code=ErrorCode.PRODUCT_OFF_SHELF)
            if cart.product.stock < cart.quantity:
                return error_response(f'商品{cart.product.name}库存不足', code=ErrorCode.PRODUCT_OUT_OF_STOCK)

            merchant_id = cart.product.merchant_id
            price = cart.product.get_price()
            subtotal = price * cart.quantity
            total_amount += subtotal

            order_item = OrderItem(
                product_id=cart.product_id,
                product_name=cart.product.name,
                product_image=cart.product.image,
                price=price,
                quantity=cart.quantity,
                subtotal=subtotal
            )
            order_items.append(order_item)

        if total_amount <= 0:
            return error_response('订单金额无效', code=ErrorCode.PARAM_ERROR)

        discount_amount = 0.00

        if coupon_id:
            user_coupon = UserCoupon.query.filter_by(
                id=coupon_id,
                user_id=current_user.id,
                status=1
            ).first()
            if not user_coupon:
                return error_response('优惠券不存在或已使用', code=ErrorCode.COUPON_NOT_AVAILABLE)
            if not user_coupon.can_use(total_amount):
                return error_response('优惠券不满足使用条件', code=ErrorCode.COUPON_NOT_AVAILABLE)
            discount_amount += calculate_coupon_discount(user_coupon.coupon, total_amount)

        if points_used > 0:
            if current_user.points < points_used:
                return error_response('积分不足', code=ErrorCode.PARAM_ERROR)
            points_value = points_used / 100
            discount_amount += points_value

        discount_amount = min(discount_amount, total_amount)
        actual_amount = total_amount - discount_amount

        delivery_fee = calculate_delivery_fee(total_amount)
        actual_amount += delivery_fee

        order = Order(
            order_no=generate_order_no(current_user.id),
            user_id=current_user.id,
            merchant_id=merchant_id,
            total_amount=total_amount,
            discount_amount=discount_amount,
            actual_amount=actual_amount,
            points_used=points_used,
            coupon_id=coupon_id,
            status=1,
            payment_status=0,
            receiver_name=receiver_name,
            receiver_phone=receiver_phone,
            receiver_address=receiver_address,
            remark=remark,
            payment_method=payment_method
        )
        db.session.add(order)
        db.session.flush()

        for item in order_items:
            item.order_id = order.id
            db.session.add(item)

        for cart in carts:
            cart.product.update_stock(
                -cart.quantity,
                operator_id=current_user.id,
                reason='订单扣减库存',
                type=2
            )
            db.session.delete(cart)

        if points_used > 0:
            current_user.update_points(
                -points_used,
                reason='订单抵扣',
                order_id=order.id
            )

        delivery = Delivery.create_from_order(order)
        db.session.add(delivery)

        return created_response(order.to_dict(), '订单创建成功')


class OrderPayResource(Resource):
    @login_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        order = Order.query.get(id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if order.user_id != current_user.id and not current_user.has_role('admin'):
            return error_response('无权限支付此订单', code=ErrorCode.PERMISSION_DENIED)

        if not order.can_pay():
            return error_response('订单状态不允许支付', code=ErrorCode.ORDER_STATUS_ERROR)

        payment_method = request.get_json(silent=True).get('payment_method', 'wechat') if request.get_json(silent=True) else 'wechat'
        order.mark_paid(payment_method=payment_method)

        points_earned = calculate_points(float(order.actual_amount))
        current_user.update_points(
            points_earned,
            reason='订单消费赠送',
            order_id=order.id
        )

        if order.coupon_id:
            user_coupon = UserCoupon.query.filter_by(id=order.coupon_id).first()
            if user_coupon:
                user_coupon.use(order.id)

        db.session.commit()
        return success_response(order.to_dict(), '支付成功')


class OrderCancelResource(Resource):
    @login_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        order = Order.query.get(id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if order.user_id != current_user.id and not current_user.has_role('admin'):
            return error_response('无权限取消此订单', code=ErrorCode.PERMISSION_DENIED)

        if not order.can_cancel():
            return error_response('订单状态不允许取消', code=ErrorCode.ORDER_STATUS_ERROR)

        data = request.get_json(silent=True) or {}
        reason = data.get('reason', '用户取消')

        order.cancel(reason=reason)

        if order.points_used > 0:
            current_user.update_points(
                order.points_used,
                reason='订单取消返还',
                order_id=order.id
            )

        if order.delivery:
            order.delivery.cancel(reason=reason)

        db.session.commit()
        return success_response(order.to_dict(), '订单已取消')


class OrderRefundResource(Resource):
    @login_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        order = Order.query.get(id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if order.user_id != current_user.id and not current_user.has_role('admin'):
            return error_response('无权限申请退款', code=ErrorCode.PERMISSION_DENIED)

        if order.status not in [2, 3, 4]:
            return error_response('订单状态不允许退款', code=ErrorCode.ORDER_STATUS_ERROR)

        data = request.get_json(silent=True) or {}
        reason = data.get('reason', '申请退款')

        order.refund(reason=reason)
        db.session.commit()

        return success_response(order.to_dict(), '退款申请已提交')


class OrderCompleteResource(Resource):
    @login_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        order = Order.query.get(id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if order.user_id != current_user.id and not current_user.has_role('admin'):
            return error_response('无权限操作此订单', code=ErrorCode.PERMISSION_DENIED)

        if order.status != 3:
            return error_response('订单状态不允许确认收货', code=ErrorCode.ORDER_STATUS_ERROR)

        order.mark_completed()

        if order.delivery:
            order.delivery.complete()

        db.session.commit()
        return success_response(order.to_dict(), '订单已完成')


class OrderReviewResource(Resource):
    @login_required
    @transactional
    def post(self, id):
        current_user = get_current_user()
        order = Order.query.get(id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if order.user_id != current_user.id:
            return error_response('无权限评价此订单', code=ErrorCode.PERMISSION_DENIED)

        if order.status != 4:
            return error_response('订单未完成，不能评价', code=ErrorCode.ORDER_STATUS_ERROR)

        existing_reviews = Review.query.filter_by(order_id=id, user_id=current_user.id).count()
        if existing_reviews > 0:
            return error_response('订单已评价', code=ErrorCode.PARAM_ERROR)

        data = request.get_json(silent=True) or {}
        reviews = data.get('reviews', [])

        if not reviews:
            return error_response('评价内容不能为空', code=ErrorCode.PARAM_ERROR)

        for item in reviews:
            order_item_id = item.get('order_item_id', type=int)
            rating = item.get('rating', type=int)
            content = item.get('content', '').strip()
            images = item.get('images', '')
            is_anonymous = item.get('is_anonymous', 0, type=int)

            order_item = OrderItem.query.filter_by(id=order_item_id, order_id=id).first()
            if not order_item:
                return error_response('订单项不存在', code=ErrorCode.PARAM_ERROR)

            if rating not in [1, 2, 3, 4, 5]:
                return error_response('评分必须是1-5星', code=ErrorCode.PARAM_ERROR)

            review = Review(
                order_id=id,
                order_item_id=order_item_id,
                product_id=order_item.product_id,
                user_id=current_user.id,
                rating=rating,
                content=content,
                images=images,
                is_anonymous=is_anonymous,
                status=1
            )
            db.session.add(review)

        db.session.commit()
        return success_response(None, '评价成功')


class OrderReceiptResource(Resource):
    @login_required
    def get(self, id):
        current_user = get_current_user()
        order = Order.query.get(id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if order.user_id != current_user.id and not current_user.has_role(['admin', 'merchant']):
            return error_response('无权限查看小票', code=ErrorCode.PERMISSION_DENIED)

        receipt_data = {
            'order_no': order.order_no,
            'created_at': order.created_at.strftime('%Y-%m-%d %H:%M:%S'),
            'receiver_name': order.receiver_name,
            'receiver_phone': order.receiver_phone,
            'receiver_address': order.receiver_address,
            'items': [{
                'name': item.product_name,
                'price': float(item.price),
                'quantity': item.quantity,
                'subtotal': float(item.subtotal)
            } for item in order.order_items],
            'total_amount': float(order.total_amount),
            'discount_amount': float(order.discount_amount),
            'actual_amount': float(order.actual_amount),
            'payment_method': order.payment_method,
            'payment_time': order.payment_time.strftime('%Y-%m-%d %H:%M:%S') if order.payment_time else ''
        }

        return success_response(receipt_data)


class OrderStatusResource(Resource):
    @merchant_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        order = Order.query.get(id)
        if not order:
            return error_response('订单不存在', code=ErrorCode.ORDER_NOT_FOUND)

        if not current_user.has_role('admin') and order.merchant_id != current_user.id:
            return error_response('无权限操作此订单', code=ErrorCode.PERMISSION_DENIED)

        data = request.get_json(silent=True) or {}
        status = data.get('status', type=int)

        if status not in [1, 2, 3, 4, 5, 6]:
            return error_response('状态值不正确', code=ErrorCode.PARAM_ERROR)

        order.status = status
        db.session.commit()

        return success_response(order.to_dict(), '订单状态已更新')
