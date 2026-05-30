from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from sqlalchemy import or_, and_
from datetime import datetime
from models import Product, Category, InventoryLog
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
    get_sort_params,
    save_upload_file,
    format_decimal
)


class ProductListResource(Resource):
    def get(self):
        page, per_page = get_pagination_params()
        sort, order = get_sort_params(default_sort='sales_count', default_order='desc')

        keyword = request.args.get('keyword', '').strip()
        category_id = request.args.get('category_id', type=int)
        status = request.args.get('status', type=int)
        is_recommended = request.args.get('is_recommended', type=int)
        merchant_id = request.args.get('merchant_id', type=int)
        min_price = request.args.get('min_price', type=float)
        max_price = request.args.get('max_price', type=float)

        query = Product.query

        if keyword:
            query = query.filter(
                or_(
                    Product.name.like(f'%{keyword}%'),
                    Product.description.like(f'%{keyword}%')
                )
            )

        if category_id:
            category_ids = [category_id]
            children = Category.query.filter_by(parent_id=category_id).all()
            category_ids.extend([c.id for c in children])
            query = query.filter(Product.category_id.in_(category_ids))

        if status is not None:
            query = query.filter_by(status=status)
        else:
            query = query.filter_by(status=1)

        if is_recommended is not None:
            query = query.filter_by(is_recommended=is_recommended)

        if merchant_id:
            query = query.filter_by(merchant_id=merchant_id)

        if min_price is not None:
            query = query.filter(Product.original_price >= min_price)

        if max_price is not None:
            query = query.filter(Product.original_price <= max_price)

        if hasattr(Product, sort):
            sort_column = getattr(Product, sort)
            if order == 'desc':
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(Product.sales_count.desc())

        total = query.count()
        products = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [p.to_dict(include_images_list=True) for p in products],
            page, per_page, total
        )

    @merchant_required
    @transactional
    def post(self):
        current_user = get_current_user()
        data = request.get_json(silent=True) or {}

        name = data.get('name', '').strip()
        category_id = data.get('category_id', type=int)
        image = data.get('image', '').strip()
        original_price = data.get('original_price', type=float)
        discount_price = data.get('discount_price', type=float)
        stock = data.get('stock', 0, type=int)
        weight = data.get('weight', type=float)
        unit = data.get('unit', '').strip()
        shelf_life = data.get('shelf_life', type=int)
        production_date = data.get('production_date', '').strip()
        origin = data.get('origin', '').strip()
        description = data.get('description', '').strip()

        if not name or not category_id or original_price is None:
            return error_response('商品名称、分类和原价不能为空', code=ErrorCode.PARAM_ERROR)

        category = Category.query.get(category_id)
        if not category:
            return error_response('分类不存在', code=ErrorCode.NOT_FOUND)

        if original_price <= 0:
            return error_response('原价必须大于0', code=ErrorCode.PARAM_ERROR)

        if discount_price is not None and discount_price < 0:
            return error_response('折扣价不能小于0', code=ErrorCode.PARAM_ERROR)

        if stock < 0:
            return error_response('库存不能小于0', code=ErrorCode.PARAM_ERROR)

        prod_date = None
        if production_date:
            try:
                prod_date = datetime.strptime(production_date, '%Y-%m-%d').date()
            except ValueError:
                return error_response('生产日期格式不正确', code=ErrorCode.PARAM_ERROR)

        product = Product(
            name=name,
            category_id=category_id,
            merchant_id=current_user.id if current_user.has_role('merchant') else None,
            image=image or None,
            original_price=original_price,
            discount_price=discount_price,
            stock=stock,
            weight=weight,
            unit=unit or None,
            shelf_life=shelf_life,
            production_date=prod_date,
            origin=origin or None,
            description=description or None,
            status=1
        )
        db.session.add(product)
        db.session.flush()

        if stock > 0:
            InventoryLog.create_log(
                product_id=product.id,
                operator_id=current_user.id,
                type=1,
                change_quantity=stock,
                before_quantity=0,
                reason='商品创建入库',
                unit_price=original_price
            )

        return created_response(product.to_dict(), '商品创建成功')


class ProductResource(Resource):
    def get(self, id):
        product = Product.query.get(id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        product.increase_views()
        db.session.commit()

        return success_response(product.to_dict(include_images_list=True, include_merchant=True))

    @merchant_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        product = Product.query.get(id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if not current_user.has_role('admin') and product.merchant_id != current_user.id:
            return error_response('无权限修改此商品', code=ErrorCode.PERMISSION_DENIED)

        data = request.get_json(silent=True) or {}

        name = data.get('name', '').strip()
        category_id = data.get('category_id', type=int)
        image = data.get('image', '').strip()
        original_price = data.get('original_price', type=float)
        discount_price = data.get('discount_price', type=float)
        weight = data.get('weight', type=float)
        unit = data.get('unit', '').strip()
        shelf_life = data.get('shelf_life', type=int)
        production_date = data.get('production_date', '').strip()
        origin = data.get('origin', '').strip()
        description = data.get('description', '').strip()
        images = data.get('images', '')

        if name:
            product.name = name

        if category_id:
            category = Category.query.get(category_id)
            if not category:
                return error_response('分类不存在', code=ErrorCode.NOT_FOUND)
            product.category_id = category_id

        if image:
            product.image = image

        if original_price is not None:
            if original_price <= 0:
                return error_response('原价必须大于0', code=ErrorCode.PARAM_ERROR)
            product.original_price = original_price

        if discount_price is not None:
            if discount_price < 0:
                return error_response('折扣价不能小于0', code=ErrorCode.PARAM_ERROR)
            product.discount_price = discount_price

        if weight is not None:
            product.weight = weight

        if unit:
            product.unit = unit

        if shelf_life is not None:
            product.shelf_life = shelf_life

        if production_date:
            try:
                product.production_date = datetime.strptime(production_date, '%Y-%m-%d').date()
            except ValueError:
                return error_response('生产日期格式不正确', code=ErrorCode.PARAM_ERROR)

        if origin:
            product.origin = origin

        if description:
            product.description = description

        if images:
            product.images = images

        db.session.commit()
        return success_response(product.to_dict(), '商品更新成功')

    @merchant_required
    @transactional
    def delete(self, id):
        current_user = get_current_user()
        product = Product.query.get(id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if not current_user.has_role('admin') and product.merchant_id != current_user.id:
            return error_response('无权限删除此商品', code=ErrorCode.PERMISSION_DENIED)

        db.session.delete(product)
        return success_response(None, '商品删除成功')


class ProductStatusResource(Resource):
    @merchant_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        product = Product.query.get(id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if not current_user.has_role('admin') and product.merchant_id != current_user.id:
            return error_response('无权限操作此商品', code=ErrorCode.PERMISSION_DENIED)

        data = request.get_json(silent=True) or {}
        status = data.get('status', type=int)

        if status not in [0, 1]:
            return error_response('状态值不正确', code=ErrorCode.PARAM_ERROR)

        product.status = status
        db.session.commit()

        return success_response(product.to_dict(), f'商品已{"上架" if status == 1 else "下架"}')


class ProductRecommendResource(Resource):
    @merchant_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        product = Product.query.get(id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if not current_user.has_role('admin') and product.merchant_id != current_user.id:
            return error_response('无权限操作此商品', code=ErrorCode.PERMISSION_DENIED)

        data = request.get_json(silent=True) or {}
        is_recommended = data.get('is_recommended', type=int)

        if is_recommended not in [0, 1]:
            return error_response('推荐状态值不正确', code=ErrorCode.PARAM_ERROR)

        product.is_recommended = is_recommended
        db.session.commit()

        return success_response(product.to_dict(), f'商品已{"设置推荐" if is_recommended == 1 else "取消推荐"}')


class ProductBatchResource(Resource):
    @merchant_required
    @transactional
    def post(self):
        current_user = get_current_user()
        data = request.get_json(silent=True) or {}

        ids = data.get('ids', [])
        action = data.get('action', '').strip()

        if not ids or not action:
            return error_response('商品ID和操作类型不能为空', code=ErrorCode.PARAM_ERROR)

        if action not in ['on_shelf', 'off_shelf', 'delete']:
            return error_response('不支持的操作类型', code=ErrorCode.PARAM_ERROR)

        query = Product.query.filter(Product.id.in_(ids))
        if not current_user.has_role('admin'):
            query = query.filter_by(merchant_id=current_user.id)

        products = query.all()

        success_count = 0
        for product in products:
            try:
                if action == 'on_shelf':
                    product.status = 1
                elif action == 'off_shelf':
                    product.status = 0
                elif action == 'delete':
                    db.session.delete(product)
                success_count += 1
            except Exception:
                continue

        db.session.commit()

        return success_response({
            'success_count': success_count,
            'total_count': len(products)
        }, f'批量操作成功，成功{success_count}条')


class ProductImageResource(Resource):
    @merchant_required
    @transactional
    def post(self, id):
        current_user = get_current_user()
        product = Product.query.get(id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if not current_user.has_role('admin') and product.merchant_id != current_user.id:
            return error_response('无权限操作此商品', code=ErrorCode.PERMISSION_DENIED)

        if 'file' not in request.files:
            return error_response('没有上传文件', code=ErrorCode.UPLOAD_ERROR)

        file = request.files['file']
        is_cover = request.form.get('is_cover', '0') == '1'

        success, path, error_msg = save_upload_file(file, subfolder='products')
        if not success:
            return error_response(error_msg, code=ErrorCode.UPLOAD_ERROR)

        full_url = f"/uploads/{path}"

        if is_cover:
            product.image = full_url
        else:
            import json
            images = []
            if product.images:
                try:
                    images = json.loads(product.images)
                except Exception:
                    images = []
            images.append(full_url)
            product.images = json.dumps(images, ensure_ascii=False)

        db.session.commit()

        return success_response({
            'url': full_url,
            'path': path
        }, '图片上传成功')


class ProductImportResource(Resource):
    @merchant_required
    @transactional
    def post(self):
        current_user = get_current_user()

        if 'file' not in request.files:
            return error_response('没有上传文件', code=ErrorCode.UPLOAD_ERROR)

        file = request.files['file']
        if not file.filename.endswith(('.xlsx', '.xls')):
            return error_response('请上传Excel文件', code=ErrorCode.FILE_TYPE_ERROR)

        try:
            import pandas as pd
            df = pd.read_excel(file)

            required_columns = ['商品名称', '分类ID', '原价']
            for col in required_columns:
                if col not in df.columns:
                    return error_response(f'缺少必要列: {col}', code=ErrorCode.PARAM_ERROR)

            success_count = 0
            fail_count = 0
            errors = []

            for idx, row in df.iterrows():
                try:
                    name = str(row['商品名称']).strip()
                    category_id = int(row['分类ID'])
                    original_price = float(row['原价'])

                    if not name or not category_id or original_price <= 0:
                        fail_count += 1
                        errors.append(f'第{idx+2}行: 数据无效')
                        continue

                    category = Category.query.get(category_id)
                    if not category:
                        fail_count += 1
                        errors.append(f'第{idx+2}行: 分类不存在')
                        continue

                    product = Product(
                        name=name,
                        category_id=category_id,
                        merchant_id=current_user.id if current_user.has_role('merchant') else None,
                        original_price=original_price,
                        discount_price=float(row.get('折扣价')) if pd.notna(row.get('折扣价')) else None,
                        stock=int(row.get('库存', 0)),
                        unit=str(row.get('单位', '')).strip() or None,
                        origin=str(row.get('产地', '')).strip() or None,
                        description=str(row.get('描述', '')).strip() or None,
                        status=1
                    )
                    db.session.add(product)
                    db.session.flush()

                    if product.stock > 0:
                        InventoryLog.create_log(
                            product_id=product.id,
                            operator_id=current_user.id,
                            type=1,
                            change_quantity=product.stock,
                            before_quantity=0,
                            reason='批量导入入库',
                            unit_price=original_price
                        )

                    success_count += 1
                except Exception as e:
                    fail_count += 1
                    errors.append(f'第{idx+2}行: {str(e)}')

            db.session.commit()

            return success_response({
                'success_count': success_count,
                'fail_count': fail_count,
                'errors': errors
            }, '导入完成')

        except Exception as e:
            return error_response(f'导入失败: {str(e)}', code=ErrorCode.UPLOAD_ERROR), 500


class ProductInventoryResource(Resource):
    @merchant_required
    def get(self, id):
        current_user = get_current_user()
        product = Product.query.get(id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if not current_user.has_role('admin') and product.merchant_id != current_user.id:
            return error_response('无权限查看此商品库存', code=ErrorCode.PERMISSION_DENIED)

        page, per_page = get_pagination_params()

        logs, total = InventoryLog.get_product_stock_logs(id, page, per_page)

        warning_stock = 10
        is_warning = product.stock <= warning_stock

        return success_response({
            'product': {
                'id': product.id,
                'name': product.name,
                'stock': product.stock,
                'unit': product.unit,
                'is_warning': is_warning,
                'warning_threshold': warning_stock
            },
            'logs': [log.to_dict() for log in logs],
            'pagination': {
                'page': page,
                'per_page': per_page,
                'total': total,
                'pages': (total + per_page - 1) // per_page
            }
        })
