from flask import request
from flask_restful import Resource
from flask_jwt_extended import get_current_user
from models import User, Order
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
    transactional
)
from utils.helpers import (
    get_pagination_params,
    is_valid_phone,
    is_valid_email,
    is_valid_username,
    hash_password
)


class UserListResource(Resource):
    @admin_required
    def get(self):
        page, per_page = get_pagination_params()
        keyword = request.args.get('keyword', '').strip()
        status = request.args.get('status', type=int)
        role_id = request.args.get('role_id', type=int)
        level = request.args.get('level', type=int)

        query = User.query

        if keyword:
            query = query.filter(
                (User.username.like(f'%{keyword}%')) |
                (User.phone.like(f'%{keyword}%')) |
                (User.nickname.like(f'%{keyword}%'))
            )

        if status is not None:
            query = query.filter_by(status=status)

        if role_id is not None:
            query = query.filter_by(role_id=role_id)

        if level is not None:
            query = query.filter_by(level=level)

        total = query.count()
        users = query.order_by(User.created_at.desc()) \
            .offset((page - 1) * per_page) \
            .limit(per_page) \
            .all()

        return paginate_response(
            [u.to_dict() for u in users],
            page, per_page, total
        )

    @admin_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}
        username = data.get('username', '').strip()
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        nickname = data.get('nickname', '').strip()
        role_id = data.get('role_id', type=int)
        status = data.get('status', 1, type=int)
        level = data.get('level', 1, type=int)

        if not username or not password:
            return error_response('用户名和密码不能为空', code=ErrorCode.PARAM_ERROR)

        if not is_valid_username(username):
            return error_response('用户名格式不正确', code=ErrorCode.PARAM_ERROR)

        if len(password) < 6:
            return error_response('密码长度不能小于6位', code=ErrorCode.PARAM_ERROR)

        if phone and not is_valid_phone(phone):
            return error_response('手机号格式不正确', code=ErrorCode.PARAM_ERROR)

        if email and not is_valid_email(email):
            return error_response('邮箱格式不正确', code=ErrorCode.PARAM_ERROR)

        if User.query.filter_by(username=username).first():
            return error_response('用户名已存在', code=ErrorCode.USER_ALREADY_EXISTS)

        if phone and User.query.filter_by(phone=phone).first():
            return error_response('手机号已被注册', code=ErrorCode.USER_ALREADY_EXISTS)

        if email and User.query.filter_by(email=email).first():
            return error_response('邮箱已被注册', code=ErrorCode.USER_ALREADY_EXISTS)

        user = User(
            username=username,
            password=hash_password(password),
            phone=phone or None,
            email=email or None,
            nickname=nickname or username,
            role_id=role_id,
            status=status,
            level=level
        )
        db.session.add(user)

        return created_response(user.to_dict(), '用户创建成功')


class UserResource(Resource):
    @admin_required
    def get(self, id):
        user = User.query.get(id)
        if not user:
            return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)
        return success_response(user.to_dict())

    @admin_required
    @transactional
    def put(self, id):
        user = User.query.get(id)
        if not user:
            return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)

        data = request.get_json(silent=True) or {}
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        nickname = data.get('nickname', '').strip()
        role_id = data.get('role_id', type=int)
        status = data.get('status', type=int)
        level = data.get('level', type=int)
        password = data.get('password', '')

        if phone:
            if not is_valid_phone(phone):
                return error_response('手机号格式不正确', code=ErrorCode.PARAM_ERROR)
            existing = User.query.filter_by(phone=phone).first()
            if existing and existing.id != id:
                return error_response('手机号已被使用', code=ErrorCode.USER_ALREADY_EXISTS)
            user.phone = phone

        if email:
            if not is_valid_email(email):
                return error_response('邮箱格式不正确', code=ErrorCode.PARAM_ERROR)
            existing = User.query.filter_by(email=email).first()
            if existing and existing.id != id:
                return error_response('邮箱已被使用', code=ErrorCode.USER_ALREADY_EXISTS)
            user.email = email

        if nickname:
            user.nickname = nickname

        if role_id is not None:
            user.role_id = role_id

        if status is not None:
            user.status = status

        if level is not None:
            user.level = level

        if password and len(password) >= 6:
            user.set_password(password)

        db.session.commit()
        return success_response(user.to_dict(), '用户更新成功')

    @admin_required
    @transactional
    def delete(self, id):
        current_user = get_current_user()
        if current_user.id == id:
            return error_response('不能删除自己', code=ErrorCode.PARAM_ERROR)

        user = User.query.get(id)
        if not user:
            return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)

        if user.role and user.role.code == 'admin':
            return error_response('不能删除管理员用户', code=ErrorCode.PERMISSION_DENIED)

        db.session.delete(user)
        return success_response(None, '用户删除成功')


class UserStatusResource(Resource):
    @admin_required
    @transactional
    def put(self, id):
        current_user = get_current_user()
        if current_user.id == id:
            return error_response('不能禁用自己', code=ErrorCode.PARAM_ERROR)

        user = User.query.get(id)
        if not user:
            return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)

        if user.role and user.role.code == 'admin':
            return error_response('不能禁用管理员用户', code=ErrorCode.PERMISSION_DENIED)

        data = request.get_json(silent=True) or {}
        status = data.get('status', type=int)

        if status not in [0, 1]:
            return error_response('状态值不正确', code=ErrorCode.PARAM_ERROR)

        user.status = status
        db.session.commit()

        return success_response(user.to_dict(), f'用户已{"启用" if status == 1 else "禁用"}')


class UserOrdersResource(Resource):
    @admin_required
    def get(self, id):
        user = User.query.get(id)
        if not user:
            return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)

        page, per_page = get_pagination_params()
        status = request.args.get('status', type=int)

        query = Order.query.filter_by(user_id=id)

        if status is not None:
            query = query.filter_by(status=status)

        total = query.count()
        orders = query.order_by(Order.created_at.desc()) \
            .offset((page - 1) * per_page) \
            .limit(per_page) \
            .all()

        return paginate_response(
            [o.to_dict() for o in orders],
            page, per_page, total
        )
