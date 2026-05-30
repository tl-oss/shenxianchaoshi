from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from models import Favorite, Product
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
from utils.helpers import get_pagination_params


class FavoriteListResource(Resource):
    @customer_required
    def get(self):
        page, per_page = get_pagination_params()

        current_user = get_current_user()
        query = Favorite.query.filter_by(user_id=current_user.id)
        query = query.order_by(Favorite.id.desc())

        total = query.count()
        favorites = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [f.to_dict(include_product=True) for f in favorites],
            page, per_page, total
        )


class FavoriteResource(Resource):
    @customer_required
    @transactional
    def post(self, id):
        product = Product.query.get(id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        current_user = get_current_user()

        existing = Favorite.query.filter_by(
            user_id=current_user.id,
            product_id=id
        ).first()
        if existing:
            return success_response(existing.to_dict(include_product=True), '已收藏')

        favorite = Favorite(
            user_id=current_user.id,
            product_id=id
        )
        db.session.add(favorite)

        return success_response(favorite.to_dict(include_product=True), '收藏成功')

    @customer_required
    @transactional
    def delete(self, id):
        current_user = get_current_user()
        favorite = Favorite.query.filter_by(
            user_id=current_user.id,
            product_id=id
        ).first()

        if not favorite:
            return error_response('未收藏该商品', code=ErrorCode.NOT_FOUND)

        db.session.delete(favorite)
        return success_response(None, '取消收藏成功')


class FavoriteCheckResource(Resource):
    @login_required
    def get(self, product_id):
        current_user = get_current_user()
        favorite = Favorite.query.filter_by(
            user_id=current_user.id,
            product_id=product_id
        ).first()

        return success_response({
            'is_favorite': favorite is not None,
            'product_id': product_id
        })
