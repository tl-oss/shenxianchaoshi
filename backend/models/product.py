from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, DECIMAL, SmallInteger, ForeignKey, Date, Index
from sqlalchemy.orm import relationship
from extensions import db, TimestampMixin


class Category(db.Model, TimestampMixin):
    __tablename__ = 'categories'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='分类ID')
    name = Column(String(50), nullable=False, comment='分类名称')
    code = Column(String(50), nullable=False, unique=True, index=True, comment='分类编码')
    parent_id = Column(Integer, default=0, index=True, comment='父分类ID')
    icon = Column(String(255), comment='分类图标')
    sort_order = Column(Integer, default=0, index=True, comment='排序')
    status = Column(SmallInteger, default=1, comment='状态: 1-启用, 0-禁用')

    products = relationship('Product', back_populates='category')

    __table_args__ = (
        Index('idx_parent_id', 'parent_id'),
        Index('idx_code', 'code'),
        Index('idx_sort', 'sort_order'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '商品分类表'
        }
    )

    def to_dict(self, include_products=False):
        data = super().to_dict()
        if include_products:
            data['products'] = [p.to_dict(include_category=False) for p in self.products]
        return data


class Product(db.Model, TimestampMixin):
    __tablename__ = 'products'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='商品ID')
    name = Column(String(100), nullable=False, index=True, comment='商品名称')
    category_id = Column(Integer, ForeignKey('categories.id'), nullable=False, index=True, comment='分类ID')
    merchant_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), index=True, comment='商户ID')
    image = Column(String(255), comment='商品图片')
    images = Column(Text, comment='多图片JSON')
    original_price = Column(DECIMAL(10, 2), nullable=False, comment='原价')
    discount_price = Column(DECIMAL(10, 2), comment='折扣价')
    stock = Column(Integer, default=0, comment='库存数量')
    weight = Column(DECIMAL(10, 2), comment='重量')
    unit = Column(String(20), comment='单位: 斤, 个, 袋等')
    shelf_life = Column(Integer, comment='保质期(天)')
    production_date = Column(Date, comment='生产日期')
    origin = Column(String(100), comment='产地')
    description = Column(Text, comment='商品描述')
    is_recommended = Column(SmallInteger, default=0, index=True, comment='是否推荐: 1-是, 0-否')
    status = Column(SmallInteger, default=1, index=True, comment='状态: 1-上架, 0-下架')
    sales_count = Column(Integer, default=0, index=True, comment='销量')
    view_count = Column(Integer, default=0, comment='浏览量')

    category = relationship('Category', back_populates='products')
    merchant = relationship('User', back_populates='merchant_products')
    carts = relationship('Cart', back_populates='product', cascade='all, delete-orphan')
    order_items = relationship('OrderItem', back_populates='product')
    inventory_logs = relationship('InventoryLog', back_populates='product')
    reviews = relationship('Review', back_populates='product')
    favorites = relationship('Favorite', back_populates='product', cascade='all, delete-orphan')

    __table_args__ = (
        Index('idx_category_id', 'category_id'),
        Index('idx_merchant_id', 'merchant_id'),
        Index('idx_status', 'status'),
        Index('idx_is_recommended', 'is_recommended'),
        Index('idx_sales', 'sales_count'),
        Index('idx_name', 'name'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '商品表',
        }
    )

    def to_dict(self, include_category=True, include_merchant=False, include_images_list=False):
        data = super().to_dict()
        if include_category and self.category:
            data['category'] = self.category.to_dict()
        else:
            data.pop('category_id', None)
        if include_merchant and self.merchant:
            data['merchant'] = self.merchant.to_dict(include_role=False)
        else:
            data.pop('merchant_id', None)
        if include_images_list and self.images:
            import json
            try:
                data['images_list'] = json.loads(self.images)
            except:
                data['images_list'] = []
        if self.production_date:
            data['production_date'] = self.production_date.strftime('%Y-%m-%d')
        data['current_price'] = float(self.discount_price) if self.discount_price else float(self.original_price)
        return data

    def update_stock(self, quantity, operator_id=None, reason='', type=2):
        from models.inventory import InventoryLog
        before_quantity = self.stock
        self.stock = max(0, self.stock + quantity)
        log = InventoryLog(
            product_id=self.id,
            operator_id=operator_id,
            type=type,
            change_quantity=quantity,
            before_quantity=before_quantity,
            after_quantity=self.stock,
            reason=reason
        )
        db.session.add(log)
        return self.stock

    def increase_sales(self, quantity=1):
        self.sales_count = (self.sales_count or 0) + quantity
        return self.sales_count

    def increase_views(self):
        self.view_count = (self.view_count or 0) + 1
        return self.view_count

    def is_available(self):
        return self.status == 1 and self.stock > 0

    def get_price(self):
        return float(self.discount_price) if self.discount_price else float(self.original_price)


class Cart(db.Model, TimestampMixin):
    __tablename__ = 'carts'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='购物车ID')
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True, comment='用户ID')
    product_id = Column(Integer, ForeignKey('products.id', ondelete='CASCADE'), nullable=False, comment='商品ID')
    quantity = Column(Integer, default=1, comment='数量')
    selected = Column(SmallInteger, default=1, comment='是否选中: 1-是, 0-否')

    user = relationship('User', back_populates='carts')
    product = relationship('Product', back_populates='carts')

    __table_args__ = (
        Index('uk_user_product', 'user_id', 'product_id', unique=True),
        Index('idx_user_id', 'user_id'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '购物车表',
        }
    )

    def to_dict(self, include_product=True, include_user=False):
        data = super().to_dict()
        if include_product and self.product:
            data['product'] = self.product.to_dict()
        else:
            data.pop('product_id', None)
        if not include_user:
            data.pop('user_id', None)
        data['subtotal'] = round(self.product.get_price() * self.quantity, 2)
        return data


class Favorite(db.Model):
    __tablename__ = 'favorites'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True, comment='用户ID')
    product_id = Column(Integer, ForeignKey('products.id', ondelete='CASCADE'), nullable=False, comment='商品ID')
    created_at = Column(DateTime, default=datetime.utcnow, comment='创建时间')

    user = relationship('User', back_populates='favorites')
    product = relationship('Product', back_populates='favorites')

    __table_args__ = (
        Index('uk_user_product', 'user_id', 'product_id', unique=True),
        Index('idx_user_id', 'user_id'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '商品收藏表',
        }
    )

    def to_dict(self, include_product=True):
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'product_id': self.product_id,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
        if include_product and self.product:
            data['product'] = self.product.to_dict()
        return data
