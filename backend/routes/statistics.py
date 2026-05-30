from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from sqlalchemy import func, and_
from datetime import datetime, timedelta
from models import Order, OrderItem, Product, User, Category, Delivery, InventoryLog
from extensions import db
from utils.response import success_response, error_response, ErrorCode
from utils.decorators import login_required, admin_required, merchant_required
from utils.helpers import format_decimal


class DashboardResource(Resource):
    @login_required
    def get(self):
        today = datetime.now().date()
        yesterday = today - timedelta(days=1)
        week_ago = today - timedelta(days=7)
        month_ago = today - timedelta(days=30)

        today_orders = Order.query.filter(
            func.date(Order.created_at) == today,
            Order.payment_status == 1
        ).all()

        today_sales = sum(float(o.actual_amount) for o in today_orders)
        today_order_count = len(today_orders)

        yesterday_orders = Order.query.filter(
            func.date(Order.created_at) == yesterday,
            Order.payment_status == 1
        ).all()
        yesterday_sales = sum(float(o.actual_amount) for o in yesterday_orders)
        yesterday_order_count = len(yesterday_orders)

        sales_trend = 0
        if yesterday_sales > 0:
            sales_trend = round((today_sales - yesterday_sales) / yesterday_sales * 100, 1)

        order_trend = 0
        if yesterday_order_count > 0:
            order_trend = round((today_order_count - yesterday_order_count) / yesterday_order_count * 100, 1)

        total_users = User.query.count()
        total_products = Product.query.filter_by(status=1).count()
        total_orders = Order.query.filter_by(payment_status=1).count()

        return success_response({
            'today_sales': format_decimal(today_sales),
            'today_order_count': today_order_count,
            'yesterday_sales': format_decimal(yesterday_sales),
            'yesterday_order_count': yesterday_order_count,
            'sales_trend': sales_trend,
            'order_trend': order_trend,
            'total_users': total_users,
            'total_products': total_products,
            'total_orders': total_orders
        })


class SalesStatisticsResource(Resource):
    @admin_required
    def get(self):
        period = request.args.get('period', 'week', '').strip()
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        if not start_date:
            if period == 'today':
                start_date = datetime.now().strftime('%Y-%m-%d')
                end_date = start_date
            elif period == 'week':
                start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
                end_date = datetime.now().strftime('%Y-%m-%d')
            elif period == 'month':
                start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
                end_date = datetime.now().strftime('%Y-%m-%d')
            else:
                start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
                end_date = datetime.now().strftime('%Y-%m-%d')

        orders = Order.query.filter(
            Order.payment_status == 1,
            Order.created_at >= start_date,
            Order.created_at <= end_date + ' 23:59:59'
        ).all()

        daily_stats = {}
        for order in orders:
            date_str = order.created_at.strftime('%Y-%m-%d')
            if date_str not in daily_stats:
                daily_stats[date_str] = {'sales': 0, 'orders': 0}
            daily_stats[date_str]['sales'] += float(order.actual_amount)
            daily_stats[date_str]['orders'] += 1

        dates = []
        sales_data = []
        orders_data = []

        current_date = datetime.strptime(start_date, '%Y-%m-%d')
        while current_date <= datetime.strptime(end_date, '%Y-%m-%d'):
            date_str = current_date.strftime('%Y-%m-%d')
            dates.append(date_str)
            if date_str in daily_stats:
                sales_data.append(format_decimal(daily_stats[date_str]['sales']))
                orders_data.append(daily_stats[date_str]['orders'])
            else:
                sales_data.append(0)
                orders_data.append(0)
            current_date += timedelta(days=1)

        return success_response({
            'dates': dates,
            'sales': sales_data,
            'orders': orders_data,
            'total_sales': format_decimal(sum(sales_data)),
            'total_orders': sum(orders_data)
        })


class ProductStatisticsResource(Resource):
    @admin_required
    def get(self):
        top_n = request.args.get('top_n', 10, type=int)
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        hot_products = db.session.query(
            Product,
            func.sum(OrderItem.quantity).label('total_quantity'),
            func.sum(OrderItem.subtotal).label('total_sales')
        ).join(
            OrderItem, OrderItem.product_id == Product.id
        ).join(
            Order, Order.id == OrderItem.order_id
        ).filter(
            Order.payment_status == 1,
            Order.created_at >= start_date,
            Order.created_at <= end_date + ' 23:59:59'
        ).group_by(
            Product.id
        ).order_by(
            func.sum(OrderItem.quantity).desc()
        ).limit(top_n).all()

        return success_response({
            'hot_products': [
                {
                    'product': p.to_dict(),
                    'total_quantity': int(total_qty or 0),
                    'total_sales': format_decimal(total_sales or 0)
                }
                for p, total_qty, total_sales in hot_products
            ]
        })


class UserStatisticsResource(Resource):
    @admin_required
    def get(self):
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        users = User.query.filter(
            User.created_at >= start_date,
            User.created_at <= end_date + ' 23:59:59'
        ).all()

        daily_stats = {}
        for user in users:
            date_str = user.created_at.strftime('%Y-%m-%d')
            if date_str not in daily_stats:
                daily_stats[date_str] = {'new_users': 0}
            daily_stats[date_str]['new_users'] += 1

        dates = []
        new_users_data = []

        current_date = datetime.strptime(start_date, '%Y-%m-%d')
        while current_date <= datetime.strptime(end_date, '%Y-%m-%d'):
            date_str = current_date.strftime('%Y-%m-%d')
            dates.append(date_str)
            new_users_data.append(daily_stats.get(date_str, {}).get('new_users', 0))
            current_date += timedelta(days=1)

        return success_response({
            'dates': dates,
            'new_users': new_users_data,
            'total_new_users': sum(new_users_data)
        })


class MerchantStatisticsResource(Resource):
    @merchant_required
    def get(self):
        current_user = get_current_user()
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        orders = Order.query.filter(
            Order.merchant_id == current_user.id,
            Order.payment_status == 1,
            Order.created_at >= start_date,
            Order.created_at <= end_date + ' 23:59:59'
        ).all()

        total_sales = sum(float(o.actual_amount) for o in orders)
        total_orders = len(orders)

        order_stats = {}
        for order in orders:
            status_name = order.get_status_name()
            if status_name not in order_stats:
                order_stats[status_name] = 0
            order_stats[status_name] += 1

        return success_response({
            'total_sales': format_decimal(total_sales),
            'total_orders': total_orders,
            'order_stats': order_stats
        })


class DeliveryStatisticsResource(Resource):
    @admin_required
    def get(self):
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        deliveries = Delivery.query.filter(
            Delivery.created_at >= start_date,
            Delivery.created_at <= end_date + ' 23:59:59'
        ).all()

        delivery_person_stats = {}
        for delivery in deliveries:
            if delivery.delivery_person_id:
                person_id = delivery.delivery_person_id
                if person_id not in delivery_person_stats:
                    delivery_person_stats[person_id] = {
                        'person': User.query.get(person_id).to_dict() if User.query.get(person_id) else None,
                        'total': 0,
                        'completed': 0
                    }
                delivery_person_stats[person_id]['total'] += 1
                if delivery.status == 4:
                    delivery_person_stats[person_id]['completed'] += 1

        return success_response({
            'total_deliveries': len(deliveries),
            'delivery_person_stats': list(delivery_person_stats.values())
        })


class InventoryStatisticsResource(Resource):
    @merchant_required
    def get(self):
        start_date = request.args.get('start_date', '').strip()
        end_date = request.args.get('end_date', '').strip()

        if not start_date:
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
        if not end_date:
            end_date = datetime.now().strftime('%Y-%m-%d')

        logs = InventoryLog.query.filter(
            InventoryLog.created_at >= start_date,
            InventoryLog.created_at <= end_date + ' 23:59:59'
        ).all()

        stats = {
            'total_in': 0,
            'total_out': 0,
            'total_loss': 0,
            'total_value': 0
        }

        for log in logs:
            if log.type == 1:
                stats['total_in'] += log.change_quantity
                stats['total_value'] += float(log.total_price or 0)
            elif log.type == 2:
                stats['total_out'] += log.change_quantity
            elif log.type == 4:
                stats['total_loss'] += log.change_quantity

        return success_response(stats)


class ReportResource(Resource):
    @admin_required
    def get(self):
        report_type = request.args.get('type', 'daily', '').strip()

        if report_type == 'daily':
            start_date = datetime.now().strftime('%Y-%m-%d')
            end_date = start_date
        elif report_type == 'weekly':
            start_date = (datetime.now() - timedelta(days=7)).strftime('%Y-%m-%d')
            end_date = datetime.now().strftime('%Y-%m-%d')
        elif report_type == 'monthly':
            start_date = (datetime.now() - timedelta(days=30)).strftime('%Y-%m-%d')
            end_date = datetime.now().strftime('%Y-%m-%d')
        else:
            start_date = request.args.get('start_date', '').strip()
            end_date = request.args.get('end_date', '').strip()

        orders = Order.query.filter(
            Order.payment_status == 1,
            Order.created_at >= start_date,
            Order.created_at <= end_date + ' 23:59:59'
        ).all()

        total_sales = sum(float(o.actual_amount) for o in orders)
        total_orders = len(orders)
        total_items = sum(len(o.items) for o in orders)

        users_count = User.query.filter(
            User.created_at >= start_date,
            User.created_at <= end_date + ' 23:59:59'
        ).count()

        return success_response({
            'report_type': report_type,
            'start_date': start_date,
            'end_date': end_date,
            'total_sales': format_decimal(total_sales),
            'total_orders': total_orders,
            'total_items': total_items,
            'new_users': users_count,
            'avg_order_value': format_decimal(total_sales / total_orders) if total_orders > 0 else 0
        })
