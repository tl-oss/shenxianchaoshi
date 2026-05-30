from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, DECIMAL, SmallInteger, ForeignKey, Index
from sqlalchemy.orm import relationship
from extensions import db, TimestampMixin


class Delivery(db.Model, TimestampMixin):
    __tablename__ = 'deliveries'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='配送ID')
    order_id = Column(Integer, ForeignKey('orders.id', ondelete='CASCADE'), nullable=False, unique=True, comment='订单ID')
    delivery_no = Column(String(32), nullable=False, unique=True, index=True, comment='配送单号')
    delivery_person_id = Column(Integer, ForeignKey('users.id', ondelete='SET NULL'), index=True, comment='配送员ID')
    status = Column(SmallInteger, default=1, index=True, comment='配送状态: 1-待接单, 2-待取货, 3-配送中, 4-已完成, 5-已取消')
    pickup_time = Column(DateTime, comment='取货时间')
    delivery_time = Column(DateTime, comment='送达时间')
    estimated_time = Column(DateTime, comment='预计送达时间')
    current_location = Column(String(255), comment='当前位置')
    delivery_fee = Column(DECIMAL(10, 2), default=0.00, comment='配送费')
    distance = Column(DECIMAL(10, 2), comment='配送距离(公里)')
    remark = Column(Text, comment='配送备注')

    order = relationship('Order', back_populates='delivery')
    delivery_person = relationship('User', back_populates='delivery_tasks')

    __table_args__ = (
        Index('idx_delivery_no', 'delivery_no'),
        Index('idx_delivery_person_id', 'delivery_person_id'),
        Index('idx_status', 'status'),
        Index('idx_created_at', 'created_at'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '配送表',
        }
    )

    def to_dict(self, include_order=True, include_delivery_person=True):
        data = super().to_dict()
        if include_order and self.order:
            data['order'] = self.order.to_dict(include_items=True, include_delivery=False)
        else:
            data.pop('order_id', None)
        if include_delivery_person and self.delivery_person:
            data['delivery_person'] = {
                'id': self.delivery_person.id,
                'username': self.delivery_person.username,
                'nickname': self.delivery_person.nickname,
                'phone': self.delivery_person.phone,
                'avatar': self.delivery_person.avatar
            }
        else:
            data.pop('delivery_person_id', None)
        if self.pickup_time:
            data['pickup_time'] = self.pickup_time.strftime('%Y-%m-%d %H:%M:%S')
        if self.delivery_time:
            data['delivery_time'] = self.delivery_time.strftime('%Y-%m-%d %H:%M:%S')
        if self.estimated_time:
            data['estimated_time'] = self.estimated_time.strftime('%Y-%m-%d %H:%M:%S')
        from flask import current_app
        data['status_text'] = current_app.config['DELIVERY_STATUS'].get(self.status, '未知')
        return data

    def can_accept(self):
        return self.status == 1 and self.delivery_person_id is None

    def can_pickup(self):
        return self.status == 2

    def can_deliver(self):
        return self.status == 2 or self.status == 3

    def can_complete(self):
        return self.status == 3

    def can_cancel(self):
        return self.status in [1, 2]

    def accept(self, delivery_person_id):
        if not self.can_accept():
            return False
        self.status = 2
        self.delivery_person_id = delivery_person_id
        return True

    def pickup(self):
        if not self.can_pickup():
            return False
        self.status = 3
        self.pickup_time = datetime.utcnow()
        return True

    def update_location(self, location):
        self.current_location = location
        db.session.commit()
        return True

    def complete(self):
        if not self.can_complete():
            return False
        self.status = 4
        self.delivery_time = datetime.utcnow()
        if self.order:
            self.order.mark_completed()
        return True

    def cancel(self, reason=''):
        if not self.can_cancel():
            return False
        self.status = 5
        self.remark = f"{self.remark or ''} 取消原因: {reason}"
        return True

    @staticmethod
    def create_from_order(order, estimated_delivery_time=None):
        from utils.helpers import generate_delivery_no
        from utils.helpers import calculate_delivery_fee
        delivery = Delivery(
            order_id=order.id,
            delivery_no=generate_delivery_no(),
            status=1,
            delivery_fee=calculate_delivery_fee(float(order.total_amount)),
            estimated_time=estimated_delivery_time
        )
        db.session.add(delivery)
        return delivery

    @staticmethod
    def get_available_deliveries(page=1, per_page=20):
        query = Delivery.query.filter_by(status=1).order_by(Delivery.created_at.asc())
        total = query.count()
        deliveries = query.offset((page - 1) * per_page).limit(per_page).all()
        return deliveries, total

    @staticmethod
    def get_delivery_person_tasks(delivery_person_id, status=None, page=1, per_page=20):
        query = Delivery.query.filter_by(delivery_person_id=delivery_person_id)
        if status is not None:
            query = query.filter_by(status=status)
        total = query.count()
        deliveries = query.order_by(Delivery.updated_at.desc()).offset((page - 1) * per_page).limit(per_page).all()
        return deliveries, total

    @staticmethod
    def get_pending_count(delivery_person_id=None):
        query = Delivery.query.filter_by(status=1)
        if delivery_person_id:
            query = query.filter(Delivery.status.in_([2, 3]), Delivery.delivery_person_id == delivery_person_id)
        return query.count()
