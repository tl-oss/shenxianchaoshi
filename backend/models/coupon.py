from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, DECIMAL, SmallInteger, ForeignKey, Index
from sqlalchemy.orm import relationship
from extensions import db, TimestampMixin


class Coupon(db.Model):
    __tablename__ = 'coupons'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='优惠券ID')
    name = Column(String(100), nullable=False, comment='优惠券名称')
    code = Column(String(50), nullable=False, unique=True, index=True, comment='优惠券码')
    type = Column(SmallInteger, nullable=False, index=True, comment='类型: 1-满减券, 2-折扣券, 3-无门槛')
    value = Column(DECIMAL(10, 2), nullable=False, comment='面值/折扣值')
    min_amount = Column(DECIMAL(10, 2), default=0.00, comment='最低使用金额')
    total_count = Column(Integer, default=0, comment='发放总量')
    used_count = Column(Integer, default=0, comment='已使用数量')
    start_time = Column(DateTime, nullable=False, comment='开始时间')
    end_time = Column(DateTime, nullable=False, comment='结束时间')
    user_level = Column(Integer, default=1, comment='适用会员等级')
    status = Column(SmallInteger, default=1, index=True, comment='状态: 1-启用, 0-禁用')
    description = Column(Text, comment='使用说明')
    created_at = Column(DateTime, default=datetime.utcnow, comment='创建时间')

    user_coupons = relationship('UserCoupon', back_populates='coupon')

    __table_args__ = (
        Index('idx_code', 'code'),
        Index('idx_type', 'type'),
        Index('idx_status', 'status'),
        Index('idx_time', 'start_time', 'end_time'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '优惠券表',
        }
    )

    def to_dict(self, include_available_count=True):
        data = {
            'id': self.id,
            'name': self.name,
            'code': self.code,
            'type': self.type,
            'value': float(self.value),
            'min_amount': float(self.min_amount),
            'total_count': self.total_count,
            'used_count': self.used_count,
            'start_time': self.start_time.strftime('%Y-%m-%d %H:%M:%S') if self.start_time else '',
            'end_time': self.end_time.strftime('%Y-%m-%d %H:%M:%S') if self.end_time else '',
            'user_level': self.user_level,
            'status': self.status,
            'description': self.description,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
        from flask import current_app
        data['type_text'] = current_app.config['COUPON_TYPE'].get(self.type, '未知')
        if include_available_count:
            data['available_count'] = self.total_count - self.used_count
        return data

    def is_available(self, user_level=1):
        now = datetime.utcnow()
        return (
            self.status == 1 and
            self.start_time <= now <= self.end_time and
            self.used_count < self.total_count and
            user_level >= self.user_level
        )

    def can_use(self, total_amount=0, user_level=1):
        if not self.is_available(user_level):
            return False
        return total_amount >= float(self.min_amount)

    def calculate_discount(self, total_amount):
        if not self.can_use(total_amount):
            return 0.00
        if self.type == 1:
            return min(float(self.value), total_amount)
        elif self.type == 2:
            return total_amount * (1 - float(self.value))
        elif self.type == 3:
            return min(float(self.value), total_amount)
        return 0.00

    def increment_used(self):
        self.used_count += 1
        return self.used_count

    @staticmethod
    def get_available_coupons(user_level=1):
        now = datetime.utcnow()
        return Coupon.query.filter(
            Coupon.status == 1,
            Coupon.start_time <= now,
            Coupon.end_time >= now,
            Coupon.used_count < Coupon.total_count,
            Coupon.user_level <= user_level
        ).order_by(Coupon.created_at.desc()).all()

    @staticmethod
    def get_valid_coupon_by_code(code):
        now = datetime.utcnow()
        return Coupon.query.filter(
            Coupon.code == code,
            Coupon.status == 1,
            Coupon.start_time <= now,
            Coupon.end_time >= now
        ).first()


class UserCoupon(db.Model):
    __tablename__ = 'user_coupons'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True, comment='用户ID')
    coupon_id = Column(Integer, ForeignKey('coupons.id'), nullable=False, index=True, comment='优惠券ID')
    order_id = Column(Integer, ForeignKey('orders.id', ondelete='SET NULL'), index=True, comment='使用订单ID')
    status = Column(SmallInteger, default=1, index=True, comment='状态: 1-未使用, 2-已使用, 3-已过期')
    used_time = Column(DateTime, comment='使用时间')
    expire_time = Column(DateTime, nullable=False, comment='过期时间')
    created_at = Column(DateTime, default=datetime.utcnow, comment='创建时间')

    user = relationship('User', back_populates='user_coupons')
    coupon = relationship('Coupon', back_populates='user_coupons')
    order = relationship('Order', back_populates='user_coupon')

    __table_args__ = (
        Index('idx_user_id', 'user_id'),
        Index('idx_coupon_id', 'coupon_id'),
        Index('idx_status', 'status'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '用户优惠券表',
        }
    )

    def to_dict(self, include_coupon=True, include_order=False):
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'coupon_id': self.coupon_id,
            'order_id': self.order_id,
            'status': self.status,
            'used_time': self.used_time.strftime('%Y-%m-%d %H:%M:%S') if self.used_time else '',
            'expire_time': self.expire_time.strftime('%Y-%m-%d %H:%M:%S') if self.expire_time else '',
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
        status_text = {1: '未使用', 2: '已使用', 3: '已过期'}
        data['status_text'] = status_text.get(self.status, '未知')
        if include_coupon and self.coupon:
            data['coupon'] = self.coupon.to_dict()
        if include_order and self.order:
            data['order'] = {'id': self.order.id, 'order_no': self.order.order_no}
        return data

    def is_available(self):
        if self.status != 1:
            return False
        now = datetime.utcnow()
        if now > self.expire_time:
            self.mark_expired()
        return self.status == 1

    def can_use(self, total_amount=0):
        if not self.is_available():
            return False
        return self.coupon and self.coupon.can_use(total_amount)

    def use(self, order_id):
        if not self.is_available():
            return False
        self.status = 2
        self.order_id = order_id
        self.used_time = datetime.utcnow()
        if self.coupon:
            self.coupon.increment_used()
        return True

    def mark_expired(self):
        if self.status == 1:
            self.status = 3
            db.session.commit()
        return True

    @staticmethod
    def issue_coupon(user_id, coupon_id, expire_days=30):
        coupon = Coupon.query.get(coupon_id)
        if not coupon:
            return None
        existing = UserCoupon.query.filter_by(
            user_id=user_id,
            coupon_id=coupon_id,
            status=1
        ).first()
        if existing:
            return existing
        user_coupon = UserCoupon(
            user_id=user_id,
            coupon_id=coupon_id,
            status=1,
            expire_time=datetime.utcnow() + datetime.timedelta(days=expire_days)
        )
        db.session.add(user_coupon)
        return user_coupon

    @staticmethod
    def get_user_available_coupons(user_id, status=None):
        query = UserCoupon.query.filter_by(user_id=user_id)
        if status is not None:
            query = query.filter_by(status=status)
        return query.order_by(UserCoupon.created_at.desc()).all()


class PointsLog(db.Model):
    __tablename__ = 'points_logs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    user_id = Column(Integer, ForeignKey('users.id', ondelete='CASCADE'), nullable=False, index=True, comment='用户ID')
    type = Column(SmallInteger, nullable=False, index=True, comment='类型: 1-获取, 2-消费, 3-过期')
    points = Column(Integer, nullable=False, comment='变动积分')
    before_points = Column(Integer, nullable=False, comment='变动前积分')
    after_points = Column(Integer, nullable=False, comment='变动后积分')
    order_id = Column(Integer, ForeignKey('orders.id', ondelete='SET NULL'), index=True, comment='关联订单ID')
    reason = Column(String(255), comment='变动原因')
    created_at = Column(DateTime, default=datetime.utcnow, index=True, comment='创建时间')

    user = relationship('User', back_populates='points_logs')

    __table_args__ = (
        Index('idx_user_id', 'user_id'),
        Index('idx_type', 'type'),
        Index('idx_created_at', 'created_at'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '积分记录表',
        }
    )

    def to_dict(self):
        data = {
            'id': self.id,
            'user_id': self.user_id,
            'type': self.type,
            'points': self.points,
            'before_points': self.before_points,
            'after_points': self.after_points,
            'order_id': self.order_id,
            'reason': self.reason,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else ''
        }
        type_text = {1: '获取', 2: '消费', 3: '过期'}
        data['type_text'] = type_text.get(self.type, '未知')
        return data


class SystemConfig(db.Model):
    __tablename__ = 'system_configs'

    id = Column(Integer, primary_key=True, autoincrement=True)
    config_key = Column(String(100), nullable=False, unique=True, index=True, comment='配置键')
    config_value = Column(Text, comment='配置值')
    description = Column(String(255), comment='配置描述')
    created_at = Column(DateTime, default=datetime.utcnow, comment='创建时间')
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, comment='更新时间')

    __table_args__ = (
        Index('idx_config_key', 'config_key'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '系统配置表',
        }
    )

    def to_dict(self):
        return {
            'id': self.id,
            'config_key': self.config_key,
            'config_value': self.config_value,
            'description': self.description,
            'created_at': self.created_at.strftime('%Y-%m-%d %H:%M:%S') if self.created_at else '',
            'updated_at': self.updated_at.strftime('%Y-%m-%d %H:%M:%S') if self.updated_at else ''
        }

    @staticmethod
    def get_value(key, default=None):
        config = SystemConfig.query.filter_by(config_key=key).first()
        if config:
            return config.config_value
        return default

    @staticmethod
    def set_value(key, value, description=''):
        config = SystemConfig.query.filter_by(config_key=key).first()
        if config:
            config.config_value = value
            if description:
                config.description = description
        else:
            config = SystemConfig(
                config_key=key,
                config_value=value,
                description=description
            )
            db.session.add(config)
        db.session.commit()
        return config

    @staticmethod
    def get_all_configs():
        configs = SystemConfig.query.all()
        return {c.config_key: c.config_value for c in configs}
