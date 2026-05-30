from datetime import datetime
from sqlalchemy import Column, Integer, String, DateTime, Text, DECIMAL, SmallInteger, ForeignKey, Table, Index
from sqlalchemy.orm import relationship
from extensions import db, TimestampMixin


role_permissions = Table(
    'role_permissions',
    db.metadata,
    Column('id', Integer, primary_key=True, autoincrement=True),
    Column('role_id', Integer, ForeignKey('roles.id', ondelete='CASCADE'), nullable=False, index=True),
    Column('permission_id', Integer, ForeignKey('permissions.id', ondelete='CASCADE'), nullable=False, index=True),
    Column('created_at', DateTime, default=datetime.utcnow),
    Index('uk_role_permission', 'role_id', 'permission_id', unique=True),
    extend_existing=True
)


class Role(db.Model, TimestampMixin):
    __tablename__ = 'roles'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='角色ID')
    name = Column(String(50), nullable=False, unique=True, comment='角色名称')
    code = Column(String(50), nullable=False, unique=True, index=True, comment='角色编码')
    description = Column(String(255), comment='角色描述')

    users = relationship('User', back_populates='role')
    permissions = relationship('Permission', secondary=role_permissions, back_populates='roles')

    __table_args__ = {
        'mysql_engine': 'InnoDB',
        'mysql_charset': 'utf8mb4',
        'comment': '角色表'
    }

    def to_dict(self, include_permissions=True):
        data = super().to_dict()
        if include_permissions:
            data['permissions'] = [p.to_dict(include_roles=False) for p in self.permissions]
        return data

    def has_permission(self, permission_code):
        return any(p.code == permission_code for p in self.permissions)


class Permission(db.Model, TimestampMixin):
    __tablename__ = 'permissions'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='权限ID')
    name = Column(String(100), nullable=False, comment='权限名称')
    code = Column(String(100), nullable=False, unique=True, index=True, comment='权限编码')
    resource = Column(String(100), index=True, comment='资源类型')
    action = Column(String(50), comment='操作类型')
    description = Column(String(255), comment='权限描述')

    roles = relationship('Role', secondary=role_permissions, back_populates='permissions')

    __table_args__ = {
        'mysql_engine': 'InnoDB',
        'mysql_charset': 'utf8mb4',
        'comment': '权限表'
    }

    def to_dict(self, include_roles=False):
        data = super().to_dict(include_timestamps=False)
        if include_roles:
            data['roles'] = [r.to_dict(include_permissions=False) for r in self.roles]
        return data


class User(db.Model, TimestampMixin):
    __tablename__ = 'users'

    id = Column(Integer, primary_key=True, autoincrement=True, comment='用户ID')
    username = Column(String(50), nullable=False, unique=True, index=True, comment='用户名')
    password = Column(String(255), nullable=False, comment='密码')
    phone = Column(String(20), unique=True, index=True, comment='手机号')
    email = Column(String(100), unique=True, comment='邮箱')
    nickname = Column(String(50), comment='昵称')
    avatar = Column(String(255), comment='头像')
    role_id = Column(Integer, ForeignKey('roles.id', ondelete='SET NULL'), index=True, comment='角色ID')
    status = Column(SmallInteger, default=1, index=True, comment='状态: 1-正常, 0-禁用')
    points = Column(Integer, default=0, comment='会员积分')
    level = Column(Integer, default=1, comment='会员等级: 1-普通, 2-白银, 3-黄金, 4-钻石')
    balance = Column(DECIMAL(10, 2), default=0.00, comment='账户余额')
    address = Column(Text, comment='收货地址')
    last_login_at = Column(DateTime, comment='最后登录时间')

    role = relationship('Role', back_populates='users')
    carts = relationship('Cart', back_populates='user', cascade='all, delete-orphan')
    orders = relationship('Order', foreign_keys='Order.user_id', back_populates='user')
    merchant_orders = relationship('Order', foreign_keys='Order.merchant_id', back_populates='merchant')
    merchant_products = relationship('Product', back_populates='merchant')
    delivery_tasks = relationship('Delivery', back_populates='delivery_person')
    inventory_logs = relationship('InventoryLog', back_populates='operator')
    user_coupons = relationship('UserCoupon', back_populates='user', cascade='all, delete-orphan')
    reviews = relationship('Review', back_populates='user')
    favorites = relationship('Favorite', back_populates='user', cascade='all, delete-orphan')
    points_logs = relationship('PointsLog', back_populates='user', cascade='all, delete-orphan')

    __table_args__ = (
        Index('idx_username', 'username'),
        Index('idx_phone', 'phone'),
        Index('idx_role_id', 'role_id'),
        Index('idx_status', 'status'),
        {
            'mysql_engine': 'InnoDB',
            'mysql_charset': 'utf8mb4',
            'comment': '用户表'
        }
    )

    def to_dict(self, include_role=True, include_sensitive=False):
        data = super().to_dict()
        if not include_sensitive:
            data.pop('password', None)
        if include_role and self.role:
            data['role'] = self.role.to_dict()
        else:
            data.pop('role_id', None)
        if 'last_login_at' in data and data['last_login_at'] and isinstance(data['last_login_at'], str):
            pass
        elif self.last_login_at:
            data['last_login_at'] = self.last_login_at.strftime('%Y-%m-%d %H:%M:%S')
        return data

    def get_permissions(self):
        if not self.role:
            return []
        if self.role.code == 'admin':
            return ['*']
        return [p.code for p in self.role.permissions]

    def has_permission(self, permission_code):
        permissions = self.get_permissions()
        if '*' in permissions:
            return True
        return permission_code in permissions

    def has_role(self, role_code):
        if not self.role:
            return False
        return self.role.code == role_code

    def update_last_login(self):
        self.last_login_at = datetime.utcnow()
        db.session.commit()

    def update_points(self, points_change, reason='', order_id=None):
        from models.coupon import PointsLog
        before_points = self.points
        self.points = max(0, self.points + points_change)
        log = PointsLog(
            user_id=self.id,
            type=1 if points_change > 0 else 2,
            points=points_change,
            before_points=before_points,
            after_points=self.points,
            order_id=order_id,
            reason=reason
        )
        db.session.add(log)
        return self.points

    def check_password(self, password):
        from utils.helpers import verify_password
        return verify_password(password, self.password)

    def set_password(self, password):
        from utils.helpers import hash_password
        self.password = hash_password(password)
