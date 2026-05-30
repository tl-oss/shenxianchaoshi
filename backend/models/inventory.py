from datetime import datetime
from sqlalchemy import Column, Integer, DateTime, DECIMAL, SmallInteger, ForeignKey, String, Date, Index
from sqlalchemy.orm import relationship
from extensions import db, TimestampMixin


class InventoryLog(db.Model):
    __tablename__ = 'inventory_logs'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='日志ID')
    product_id = Column(Integer, ForeignKey('products.id'), nullable=False, index=True, comment='商品ID')
    operator_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), index=True, comment='操作人ID')
    type = Column(SmallInteger, nullable=False, index=True, comment='类型: 1-入库, 2-出库, 3-盘点, 4-损耗')
    change_quantity = Column(Integer, nullable=False, comment='变动数量')
    before_quantity = Column(Integer, nullable=False, comment='变动前数量')
    after_quantity = Column(Integer, nullable=False, comment='变动后数量')
    unit_price = Column(DECIMAL(10, 2), comment='单价')
    total_price = Column(DECIMAL(10, 2), comment='总价')
    reason = Column(String(255), comment='变动原因')
    batch_no = Column(String(50), comment='批次号')
    production_date = Column(Date, comment='生产日期')
    expiry_date = Column(Date, comment='过期日期')
    created_at = Column(DateTime, default=datetime.utcnow, index=True, comment='创建时间')

    product = relationship('Product', back_populates='inventory_logs')
    operator = relationship('User', back_populates='inventory_logs')

    __table_args__ = (
        Index('idx_product_id', 'product_id'),
        Index('idx_type', 'type'),
        Index('idx_created_at', 'created_at'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '库存日志表',
        }
    )

    def to_dict(self, include_product=True, include_operator=True):
        data = {
            'id': self.id,
            'product_id': self.product_id,
            'operator_id': self.operator_id,
            'type': self.type,
            'change_quantity': self.change_quantity,
            'before_quantity': self.before_quantity,
            'after_quantity': self.after_quantity,
            'unit_price': float(self.unit_price) if self.unit_price else None,
            'total_price': float(self.total_price) if self.total_price else None,
            'reason': self.reason,
            'batch_no': self.batch_no,
            'production_date': self.production_date.strftime('%Y-%m-%d') if self.production_date else None,
            'expiry_date': self.expiry_date.strftime('%Y-%m-%d') if self.expiry_date else None,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
        from flask import current_app
        data['type_text'] = current_app.config['INVENTORY_TYPE'].get(self.type, '未知')
        if include_product and self.product:
            data['product'] = {
                'id': self.product.id,
                'name': self.product.name,
                'image': self.product.image,
                'unit': self.product.unit
            }
        if include_operator and self.operator:
            data['operator'] = {
                'id': self.operator.id,
                'username': self.operator.username,
                'nickname': self.operator.nickname
            }
        return data

    @staticmethod
    def create_log(product_id, operator_id, type, change_quantity, before_quantity, **kwargs):
        log = InventoryLog(
            product_id=product_id,
            operator_id=operator_id,
            type=type,
            change_quantity=change_quantity,
            before_quantity=before_quantity,
            after_quantity=before_quantity + change_quantity,
            **kwargs
        )
        if kwargs.get('unit_price') and change_quantity:
            log.total_price = float(kwargs['unit_price']) * abs(change_quantity)
        db.session.add(log)
        return log

    @staticmethod
    def get_product_stock_logs(product_id, page=1, per_page=20):
        query = InventoryLog.query.filter_by(product_id=product_id).order_by(InventoryLog.created_at.desc())
        total = query.count()
        logs = query.offset((page - 1) * per_page).limit(per_page).all()
        return logs, total

    @staticmethod
    def get_low_stock_products(threshold=10):
        from models.product import Product
        return Product.query.filter(
            Product.status == 1,
            Product.stock <= threshold
        ).order_by(Product.stock.asc()).all()

    @staticmethod
    def get_expiring_products(days=7):
        from models.product import Product
        from sqlalchemy import and_, func
        today = datetime.utcnow().date()
        expiry_date = today + datetime.timedelta(days=days)
        return InventoryLog.query.filter(
            InventoryLog.expiry_date.isnot(None),
            InventoryLog.expiry_date <= expiry_date,
            InventoryLog.after_quantity > 0
        ).distinct(InventoryLog.product_id).all()
