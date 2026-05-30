from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from models import Cart, Product
from extensions import db
from utils.response import (
    success_response,
    error_response,
    ErrorCode,
    paginate_response
)
from utils.decorators import (
    login_required,
    transactional
)
from utils.helpers import get_pagination_params


class CartListResource(Resource):
    @login_required
    def get(self):
        current_user = get_current_user()
        page, per_page = get_pagination_params()

        query = Cart.query.filter_by(user_id=current_user.id)
        total = query.count()
        carts = query.order_by(Cart.created_at.desc()) \
            .offset((page - 1) * per_page) \
            .limit(per_page) \
            .all()

        return paginate_response(
            [c.to_dict() for c in carts],
            page, per_page, total
        )

    @login_required
    @transactional
    def post(self):
        current_user = get_current_user()
        data = request.get_json(silent=True) or {}
        product_id = data.get('product_id', type=int)
        quantity = data.get('quantity', 1, type=int)
        selected = data.get('selected', 1, type=int)

        if not product_id:
            return error_response('商品ID不能为空', code=ErrorCode.PARAM_ERROR)

        product = Product.query.get(product_id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if product.status != 1:
            return error_response('商品已下架', code=ErrorCode.PRODUCT_OFF_SHELF)

        if quantity <= 0:
            return error_response('数量必须大于0', code=ErrorCode.PARAM_ERROR)

        if product.stock < quantity:
            return error_response('商品库存不足', code=ErrorCode.PRODUCT_OUT_OF_STOCK)

        cart = Cart.query.filter_by(user_id=current_user.id, product_id=product_id).first()
        if cart:
            new_quantity = cart.quantity + quantity
            if product.stock < new_quantity:
                return error_response('商品库存不足', code=ErrorCode.PRODUCT_OUT_OF_STOCK)
            cart.quantity = new_quantity
            cart.selected = selected
        else:
            cart = Cart(
                user_id=current_user.id,
                product_id=product_id,
                quantity=quantity,
                selected=selected
            )
            db.session.add(cart)

        return success_response(cart.to_dict(), '添加成功')


class CartResource(Resource):
    @login_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        cart = Cart.query.filter_by(id=id, user_id=current_user.id).first()
        if not cart:
            return error_response('购物车商品不存在', code=ErrorCode.CART_ITEM_NOT_FOUND)

        data = request.get_json(silent=True) or {}
        quantity = data.get('quantity', type=int)
        selected = data.get('selected', type=int)

        if quantity is not None:
            if quantity <= 0:
                return error_response('数量必须大于0', code=ErrorCode.PARAM_ERROR)
            if cart.product.stock < quantity:
                return error_response('商品库存不足', code=ErrorCode.PRODUCT_OUT_OF_STOCK)
            cart.quantity = quantity

        if selected is not None:
            cart.selected = selected

        db.session.commit()
        return success_response(cart.to_dict(), '更新成功')

    @login_required
    @transactional
    def delete(self, id):
        current_user = get_current_user()
        cart = Cart.query.filter_by(id=id, user_id=current_user.id).first()
        if not cart:
            return error_response('购物车商品不存在', code=ErrorCode.CART_ITEM_NOT_FOUND)

        db.session.delete(cart)
        return success_response(None, '删除成功')


class CartClearResource(Resource):
    @login_required
    @transactional
    def post(self):
        current_user = get_current_user()
        Cart.query.filter_by(user_id=current_user.id).delete()
        return success_response(None, '清空成功')


class CartSelectedResource(Resource):
    @login_required
    @transactional
    def post(self):
        current_user = get_current_user()
        data = request.get_json(silent=True) or {}
        ids = data.get('ids', [])
        selected = data.get('selected', 1, type=int)

        query = Cart.query.filter_by(user_id=current_user.id)
        if ids:
            query = query.filter(Cart.id.in_(ids))

        carts = query.all()
        for cart in carts:
            cart.selected = selected

        db.session.commit()
        return success_response({'count': len(carts)}, '操作成功')


class CartTotalResource(Resource):
    @login_required
    def get(self):
        current_user = get_current_user()
        selected_only = request.args.get('selected', '1') == '1'

        query = Cart.query.filter_by(user_id=current_user.id)
        if selected_only:
            query = query.filter_by(selected=1)

        carts = query.all()

        total_amount = 0.00
        total_quantity = 0
        for cart in carts:
            if cart.product:
                total_amount += cart.product.get_price() * cart.quantity
                total_quantity += cart.quantity

        return success_response({
            'total_amount': round(total_amount, 2),
            'total_quantity': total_quantity,
            'item_count': len(carts)
        })
