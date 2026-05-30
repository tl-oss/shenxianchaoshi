from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from sqlalchemy import or_, and_
from datetime import datetime, timedelta
from models import Product, InventoryLog, SystemConfig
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
    merchant_required,
    transactional
)
from utils.helpers import (
    get_pagination_params,
    get_sort_params,
    format_decimal
)


class InventoryLogListResource(Resource):
    @merchant_required
    def get(self):
        page, per_page = get_pagination_params()
        sort, order = get_sort_params(default_sort='id', default_order='desc')

        product_id = request.args.get('product_id', type=int)
        type = request.args.get('type', type=int)
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        query = InventoryLog.query

        if product_id:
            query = query.filter_by(product_id=product_id)

        if type is not None:
            query = query.filter_by(type=type)

        if start_date:
            query = query.filter(InventoryLog.created_at >= start_date)

        if end_date:
            query = query.filter(InventoryLog.created_at <= end_date + ' 23:59:59')

        if hasattr(InventoryLog, sort):
            sort_column = getattr(InventoryLog, sort)
            if order == 'desc':
                query = query.order_by(sort_column.desc())
            else:
                query = query.order_by(sort_column.asc())
        else:
            query = query.order_by(InventoryLog.id.desc())

        total = query.count()
        logs = query.offset((page - 1) * per_page).limit(per_page).all()

        return paginate_response(
            [log.to_dict() for log in logs],
            page, per_page, total
        )


class InventoryInResource(Resource):
    @merchant_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}

        product_id = data.get('product_id', type=int)
        change_quantity = data.get('quantity', type=int)
        unit_price = data.get('unit_price', type=float)
        reason = data.get('reason', '').strip()
        batch_no = data.get('batch_no', '').strip()
        production_date = data.get('production_date', '').strip()
        shelf_life_days = data.get('shelf_life_days', type=int)

        if not product_id or not change_quantity:
            return error_response('商品ID和数量不能为空', code=ErrorCode.PARAM_ERROR)

        if change_quantity <= 0:
            return error_response('入库数量必须大于0', code=ErrorCode.PARAM_ERROR)

        product = Product.query.get(product_id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        current_user = get_current_user()
        before_quantity = product.stock
        after_quantity = before_quantity + change_quantity

        product.stock = after_quantity

        expiry_date = None
        if production_date and shelf_life_days:
            try:
                prod_date = datetime.strptime(production_date, '%Y-%m-%d')
                expiry_date = prod_date + timedelta(days=shelf_life_days)
            except ValueError:
                pass

        log = InventoryLog(
            product_id=product_id,
            operator_id=current_user.id,
            type=1,
            change_quantity=change_quantity,
            before_quantity=before_quantity,
            after_quantity=after_quantity,
            unit_price=unit_price or 0,
            total_price=format_decimal((unit_price or 0) * change_quantity),
            reason=reason,
            batch_no=batch_no,
            production_date=production_date or None,
            expiry_date=expiry_date
        )
        db.session.add(log)

        return success_response({
            'product_id': product_id,
            'before_stock': before_quantity,
            'after_stock': after_quantity,
            'change': change_quantity
        }, '入库成功')


class InventoryOutResource(Resource):
    @merchant_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}

        product_id = data.get('product_id', type=int)
        change_quantity = data.get('quantity', type=int)
        reason = data.get('reason', '').strip()

        if not product_id or not change_quantity:
            return error_response('商品ID和数量不能为空', code=ErrorCode.PARAM_ERROR)

        if change_quantity <= 0:
            return error_response('出库数量必须大于0', code=ErrorCode.PARAM_ERROR)

        product = Product.query.get(product_id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if product.stock < change_quantity:
            return error_response('库存不足', code=ErrorCode.INVENTORY_NOT_ENOUGH)

        current_user = get_current_user()
        before_quantity = product.stock
        after_quantity = before_quantity - change_quantity

        product.stock = after_quantity

        log = InventoryLog(
            product_id=product_id,
            operator_id=current_user.id,
            type=2,
            change_quantity=change_quantity,
            before_quantity=before_quantity,
            after_quantity=after_quantity,
            reason=reason
        )
        db.session.add(log)

        return success_response({
            'product_id': product_id,
            'before_stock': before_quantity,
            'after_stock': after_quantity,
            'change': -change_quantity
        }, '出库成功')


class InventoryCheckResource(Resource):
    @merchant_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}

        product_id = data.get('product_id', type=int)
        actual_quantity = data.get('actual_quantity', type=int)
        reason = data.get('reason', '盘点').strip()

        if not product_id or actual_quantity is None:
            return error_response('商品ID和实际数量不能为空', code=ErrorCode.PARAM_ERROR)

        product = Product.query.get(product_id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        current_user = get_current_user()
        before_quantity = product.stock
        change_quantity = actual_quantity - before_quantity

        if change_quantity == 0:
            return success_response({
                'product_id': product_id,
                'before_stock': before_quantity,
                'after_stock': actual_quantity,
                'change': 0,
                'message': '库存准确，无需调整'
            }, '盘点完成')

        product.stock = actual_quantity

        log = InventoryLog(
            product_id=product_id,
            operator_id=current_user.id,
            type=3,
            change_quantity=abs(change_quantity),
            before_quantity=before_quantity,
            after_quantity=actual_quantity,
            reason=reason
        )
        db.session.add(log)

        return success_response({
            'product_id': product_id,
            'before_stock': before_quantity,
            'after_stock': actual_quantity,
            'change': change_quantity
        }, '盘点完成')


class InventoryLossResource(Resource):
    @merchant_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}

        product_id = data.get('product_id', type=int)
        change_quantity = data.get('quantity', type=int)
        reason = data.get('reason', '损耗').strip()

        if not product_id or not change_quantity:
            return error_response('商品ID和损耗数量不能为空', code=ErrorCode.PARAM_ERROR)

        if change_quantity <= 0:
            return error_response('损耗数量必须大于0', code=ErrorCode.PARAM_ERROR)

        product = Product.query.get(product_id)
        if not product:
            return error_response('商品不存在', code=ErrorCode.PRODUCT_NOT_FOUND)

        if product.stock < change_quantity:
            return error_response('库存不足', code=ErrorCode.INVENTORY_NOT_ENOUGH)

        current_user = get_current_user()
        before_quantity = product.stock
        after_quantity = before_quantity - change_quantity

        product.stock = after_quantity

        log = InventoryLog(
            product_id=product_id,
            operator_id=current_user.id,
            type=4,
            change_quantity=change_quantity,
            before_quantity=before_quantity,
            after_quantity=after_quantity,
            reason=reason
        )
        db.session.add(log)

        return success_response({
            'product_id': product_id,
            'before_stock': before_quantity,
            'after_stock': after_quantity,
            'change': -change_quantity
        }, '损耗记录成功')


class InventoryWarningResource(Resource):
    @merchant_required
    def get(self):
        warning_stock_config = SystemConfig.query.filter_by(config_key='warning_stock').first()
        warning_stock = int(warning_stock_config.config_value) if warning_stock_config else 10

        products = Product.query.filter(
            Product.stock <= warning_stock,
            Product.status == 1
        ).order_by(Product.stock.asc()).all()

        return success_response({
            'warning_threshold': warning_stock,
            'count': len(products),
            'products': [p.to_dict() for p in products]
        })


class InventoryExpiryResource(Resource):
    @merchant_required
    def get(self):
        expiry_days_config = SystemConfig.query.filter_by(config_key='expiry_warning_days').first()
        expiry_days = int(expiry_days_config.config_value) if expiry_days_config else 7

        warning_date = datetime.now() + timedelta(days=expiry_days)

        logs = InventoryLog.query.filter(
            InventoryLog.type == 1,
            InventoryLog.expiry_date.isnot(None),
            InventoryLog.expiry_date <= warning_date,
            InventoryLog.expiry_date >= datetime.now()
        ).all()

        products_data = []
        seen_products = set()

        for log in logs:
            if log.product_id not in seen_products:
                seen_products.add(log.product_id)
                product = Product.query.get(log.product_id)
                if product and product.status == 1:
                    products_data.append({
                        'product': product.to_dict(),
                        'expiry_date': log.expiry_date.strftime('%Y-%m-%d') if log.expiry_date else '',
                        'days_left': (log.expiry_date - datetime.now()).days if log.expiry_date else 0,
                        'batch_no': log.batch_no
                    })

        return success_response({
            'warning_days': expiry_days,
            'count': len(products_data),
            'products': products_data
        })


class InventoryStatisticsResource(Resource):
    @merchant_required
    def get(self):
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        query = InventoryLog.query

        if start_date:
            query = query.filter(InventoryLog.created_at >= start_date)

        if end_date:
            query = query.filter(InventoryLog.created_at <= end_date + ' 23:59:59')

        logs = query.all()

        stats = {
            'total_in': 0,
            'total_out': 0,
            'total_loss': 0,
            'total_in_value': 0,
            'total_out_value': 0,
            'total_loss_value': 0,
            'in_count': 0,
            'out_count': 0,
            'loss_count': 0
        }

        for log in logs:
            if log.type == 1:
                stats['total_in'] += log.change_quantity
                stats['total_in_value'] += float(log.total_price or 0)
                stats['in_count'] += 1
            elif log.type == 2:
                stats['total_out'] += log.change_quantity
                stats['out_count'] += 1
            elif log.type == 4:
                stats['total_loss'] += log.change_quantity
                stats['loss_count'] += 1

        return success_response(stats)
