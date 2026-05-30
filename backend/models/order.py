from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, DECIMAL, SmallInteger, ForeignKey, Index
from sqlalchemy.orm import relationship
from extensions import db, TimestampMixin


class Order(db.Model, TimestampMixin):
    __tablename__ = 'orders'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='订单ID')
    order_no = Column(String(32), nullable=False, unique=True, index=True, comment='订单编号')
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True, comment='用户ID')
    merchant_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), index=True, comment='商户ID')
    total_amount = Column(DECIMAL(10, 2), nullable=False, comment='订单总金额')
    discount_amount = Column(DECIMAL(10, 2), default=0.00, comment='优惠金额')
    actual_amount = Column(DECIMAL(10, 2), nullable=False, comment='实付金额')
    points_used = Column(Integer, default=0, comment='使用积分')
    coupon_id = Column(Integer, comment='优惠券ID')
    status = Column(SmallInteger, default=1, index=True, comment='订单状态: 1-待付款, 2-待配送, 3-配送中, 4-已完成, 5-已取消, 6-已退款')
    payment_status = Column(SmallInteger, default=0, comment='支付状态: 0-未支付, 1-已支付')
    payment_time = Column(DateTime, comment='支付时间')
    payment_method = Column(String(50), comment='支付方式')
    receiver_name = Column(String(50), comment='收货人姓名')
    receiver_phone = Column(String(20), comment='收货人电话')
    receiver_address = Column(Text, comment='收货地址')
    remark = Column(Text, comment='订单备注')
    cancel_reason = Column(Text, comment='取消原因')

    user = relationship('User', foreign_keys=[user_id], back_populates='orders')
    merchant = relationship('User', foreign_keys=[merchant_id], back_populates='merchant_orders')
    order_items = relationship('OrderItem', back_populates='order', cascade='all, delete-orphan')
    delivery = relationship('Delivery', back_populates='order', uselist=False, cascade='all, delete-orphan')
    reviews = relationship('Review', back_populates='order')
    user_coupon = relationship('UserCoupon', back_populates='order', uselist=False)

    __table_args__ = (
        Index('idx_order_no', 'order_no'),
        Index('idx_user_id', 'user_id'),
        Index('idx_merchant_id', 'merchant_id'),
        Index('idx_status', 'status'),
        Index('idx_created_at', 'created_at'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '订单表',
        }
    )

    def to_dict(self, include_user=False, include_merchant=False, include_items=True, include_delivery=True):
        data = super().to_dict()
        if include_user and self.user:
            data['user'] = self.user.to_dict(include_role=False)
        else:
            data.pop('user_id', None)
        if include_merchant and self.merchant:
            data['merchant'] = self.merchant.to_dict(include_role=False)
        elif 'merchant_id' in data:
            data.pop('merchant_id', None)
        if include_items:
            data['order_items'] = [item.to_dict(include_product=True) for item in self.order_items]
        if include_delivery and self.delivery:
            data['delivery'] = self.delivery.to_dict(include_order=False)
        if self.payment_time:
            data['payment_time'] = self.payment_time.strftime('%Y-%m-%d %H:%M:%S')
        from flask import current_app
        data['status_text'] = current_app.config['ORDER_STATUS'].get(self.status, '未知')
        data['payment_status_text'] = current_app.config['PAYMENT_STATUS'].get(self.payment_status, '未知')
        return data

    def calculate_total(self):
        total = sum(item.subtotal for item in self.order_items)
        self.total_amount = total
        return float(total)

    def can_pay(self):
        return self.status == 1 and self.payment_status == 0

    def can_cancel(self):
        return self.status in [1, 2]

    def mark_paid(self, payment_method='', pay_time=None):
        self.payment_status = 1
        self.status = 2
        self.payment_time = pay_time or datetime.utcnow()
        self.payment_method = payment_method
        for item in self.order_items:
            if item.product:
                item.product.increase_sales(item.quantity)

    def mark_completed(self):
        self.status = 4

    def cancel(self, reason=''):
        self.status = 5
        self.cancel_reason = reason
        for item in self.order_items:
            if item.product:
                item.product.update_stock(item.quantity, reason='订单取消', type=1)

    def refund(self, reason=''):
        self.status = 6
        for item in self.order_items:
            if item.product:
                item.product.update_stock(item.quantity, reason='订单退款', type=1)


class OrderItem(db.Model):
    __tablename__ = 'order_items'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='明细ID')
    order_id = Column(Integer, ForeignKey('orders.id', ondelete='CASCADE'), nullable=False, index=True, comment='订单ID')
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True, comment='商品ID')
    product_name = Column(String(100), nullable=False, comment='商品名称快照')
    product_image = Column(String(255), comment='商品图片快照')
    price = Column(DECIMAL(10, 2), nullable=False, comment='单价')
    quantity = Column(Integer, nullable=False, comment='数量')
    subtotal = Column(DECIMAL(10, 2), nullable=False, comment='小计')
    created_at = Column(DateTime, default=datetime.utcnow, comment='创建时间')

    order = relationship('Order', back_populates='order_items')
    product = relationship('Product', back_populates='order_items')
    review = relationship('Review', back_populates='order_item', uselist=False)

    __table_args__ = (
        Index('idx_order_id', 'order_id'),
        Index('idx_product_id', 'product_id'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '订单明细表',
        }
    )

    def to_dict(self, include_product=False, include_order=False):
        data = {
            'id': self.id,
            'order_id': self.order_id,
            'product_id': self.product_id,
            'product_name': self.product_name,
            'product_image': self.product_image,
            'price': float(self.price),
            'quantity': self.quantity,
            'subtotal': float(self.subtotal),
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
        if include_product and self.product:
            data['product'] = self.product.to_dict()
        if include_order and self.order:
            data['order'] = self.order.to_dict(include_items=False)
        return data

    def calculate_subtotal(self):
        self.subtotal = float(self.price) * self.quantity
        return self.subtotal


class Review(db.Model, TimestampMixin):
    __tablename__ = 'reviews'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='评论ID')
    order_id = Column(Integer, ForeignKey('orders.id'), nullable=False, comment='订单ID')
    order_item_id = Column(Integer, ForeignKey('order_items.id'), nullable=False, comment='订单明细ID')
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True, comment='商品ID')
    user_id = Column(Integer, ForeignKey('users.id'), nullable=False, index=True, comment='用户ID')
    rating = Column(SmallInteger, nullable=False, index=True, comment='评分: 1-5星')
    content = Column(Text, comment='评论内容')
    images = Column(Text, comment='评论图片JSON')
    merchant_reply = Column(Text, comment='商家回复')
    reply_time = Column(DateTime, comment='回复时间')
    is_anonymous = Column(SmallInteger, default=0, comment='是否匿名: 1-是, 0-否')
    status = Column(SmallInteger, default=1, comment='状态: 1-显示, 0-隐藏')

    order = relationship('Order', back_populates='reviews')
    order_item = relationship('OrderItem', back_populates='review')
    product = relationship('Product', back_populates='reviews')
    user = relationship('User', back_populates='reviews')

    __table_args__ = (
        Index('idx_product_id', 'product_id'),
        Index('idx_user_id', 'user_id'),
        Index('idx_rating', 'rating'),
        Index('idx_created_at', 'created_at'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '评论表',
        }
    )

    def to_dict(self, include_product=True, include_user=True, include_order=False):
        data = super().to_dict()
        if include_product and self.product:
            data['product'] = self.product.to_dict(include_category=False)
        else:
            data.pop('product_id', None)
        if include_user and self.user:
            if self.is_anonymous:
                data['user'] = {'nickname': '匿名用户', 'avatar': None}
            else:
                data['user'] = {'id': self.user.id, 'nickname': self.user.nickname, 'avatar': self.user.avatar}
        else:
            data.pop('user_id', None)
        if not include_order:
            data.pop('order_id', None)
            data.pop('order_item_id', None)
        if self.reply_time:
            data['reply_time'] = self.reply_time.strftime('%Y-%m-%d %H:%M:%S')
        if self.images:
            import json
            try:
                data['images_list'] = json.loads(self.images)
            except:
                data['images_list'] = []
        return data
