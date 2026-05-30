from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from models import Category, Product
from extensions import db
from utils.response import (
    success_response,
    error_response,
    ErrorCode,
    created_response
)
from utils.decorators import (
    login_required,
    admin_required,
    merchant_required,
    transactional
)
from utils.helpers import build_tree


class CategoryListResource(Resource):
    def get(self):
        status = request.args.get('status', type=int)
        tree = request.args.get('tree', '1', type=str) == '1'

        query = Category.query

        if status is not None:
            query = query.filter_by(status=status)

        categories = query.order_by(Category.sort_order.asc(), Category.id.asc()).all()
        category_list = [c.to_dict() for c in categories]

        if tree:
            category_tree = build_tree(category_list, parent_id=0)
            return success_response(category_tree)

        return success_response(category_list)

    @merchant_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}
        name = data.get('name', '').strip()
        code = data.get('code', '').strip()
        parent_id = data.get('parent_id', 0, type=int)
        icon = data.get('icon', '').strip()
        sort_order = data.get('sort_order', 0, type=int)
        status = data.get('status', 1, type=int)

        if not name or not code:
            return error_response('分类名称和编码不能为空', code=ErrorCode.PARAM_ERROR)

        if Category.query.filter_by(code=code).first():
            return error_response('分类编码已存在', code=ErrorCode.PARAM_ERROR)

        if parent_id > 0:
            parent = Category.query.get(parent_id)
            if not parent:
                return error_response('父分类不存在', code=ErrorCode.PARAM_ERROR)

        category = Category(
            name=name,
            code=code,
            parent_id=parent_id,
            icon=icon or None,
            sort_order=sort_order,
            status=status
        )
        db.session.add(category)

        return created_response(category.to_dict(), '分类创建成功')


class CategoryResource(Resource):
    def get(self, id):
        category = Category.query.get(id)
        if not category:
            return error_response('分类不存在', code=ErrorCode.NOT_FOUND)
        return success_response(category.to_dict(include_products=True))

    @merchant_required
    @transactional
    def put(self, id):
        category = Category.query.get(id)
        if not category:
            return error_response('分类不存在', code=ErrorCode.NOT_FOUND)

        data = request.get_json(silent=True) or {}
        name = data.get('name', '').strip()
        code = data.get('code', '').strip()
        parent_id = data.get('parent_id', type=int)
        icon = data.get('icon', '').strip()
        sort_order = data.get('sort_order', type=int)
        status = data.get('status', type=int)

        if name:
            category.name = name

        if code:
            existing = Category.query.filter_by(code=code).first()
            if existing and existing.id != id:
                return error_response('分类编码已存在', code=ErrorCode.PARAM_ERROR)
            category.code = code

        if parent_id is not None:
            if parent_id > 0:
                parent = Category.query.get(parent_id)
                if not parent:
                    return error_response('父分类不存在', code=ErrorCode.PARAM_ERROR)
                if parent_id == id:
                    return error_response('不能将自己设为父分类', code=ErrorCode.PARAM_ERROR)
            category.parent_id = parent_id

        if icon:
            category.icon = icon

        if sort_order is not None:
            category.sort_order = sort_order

        if status is not None:
            category.status = status

        db.session.commit()
        return success_response(category.to_dict(), '分类更新成功')

    @admin_required
    @transactional
    def delete(self, id):
        category = Category.query.get(id)
        if not category:
            return error_response('分类不存在', code=ErrorCode.NOT_FOUND)

        children = Category.query.filter_by(parent_id=id).count()
        if children > 0:
            return error_response('该分类下有子分类，无法删除', code=ErrorCode.PARAM_ERROR)

        products = Product.query.filter_by(category_id=id).count()
        if products > 0:
            return error_response('该分类下有商品，无法删除', code=ErrorCode.PARAM_ERROR)

        db.session.delete(category)
        return success_response(None, '分类删除成功')
