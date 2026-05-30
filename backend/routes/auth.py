from flask import request
from flask_restful import Resource
from flask_jwt_extended import (
    create_access_token,
    create_refresh_token,
    get_jwt_identity,
    get_current_user,
    jwt_required
)
from datetime import timedelta
from models import User
from extensions import db, get_redis_client
from utils.response import (
    success_response,
    error_response,
    ErrorCode,
    created_response
)
from utils.decorators import login_required, transactional
from utils.helpers import (
    is_valid_phone,
    is_valid_email,
    is_valid_username,
    hash_password
)


class LoginResource(Resource):
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}
        # #region debug-point H2
        try:
            import json
            import urllib.request
            debug_data = {
                'sessionId': 'frontend-login-error',
                'runId': 'run-1',
                'hypothesisId': 'H2',
                'location': 'backend/routes/auth.py:LoginResource.post',
                'message': 'Backend login request received',
                'level': 'info',
                'timestamp': __import__('time').time() * 1000,
                'data': {
                    'receivedKeys': list(data.keys()),
                    'receivedAccount': data.get('account'),
                    'receivedUsername': data.get('username'),
                    'passwordProvided': bool(data.get('password'))
                }
            }
            req = urllib.request.Request(
                'http://127.0.0.1:7777/event',
                data=json.dumps(debug_data).encode('utf-8'),
                headers={'Content-Type': 'application/json'},
                method='POST'
            )
            urllib.request.urlopen(req, timeout=1)
        except:
            pass
        # #endregion
        account = data.get('account', '').strip()
        password = data.get('password', '')

        if not account or not password:
            # #region debug-point H2
            try:
                import json
                import urllib.request
                debug_data = {
                    'sessionId': 'frontend-login-error',
                    'runId': 'run-1',
                    'hypothesisId': 'H2',
                    'location': 'backend/routes/auth.py:LoginResource.post',
                    'message': 'Backend login validation failed - account empty',
                    'level': 'error',
                    'timestamp': __import__('time').time() * 1000,
                    'data': {
                        'accountReceived': account,
                        'passwordReceived': bool(password)
                    }
                }
                req = urllib.request.Request(
                    'http://127.0.0.1:7777/event',
                    data=json.dumps(debug_data).encode('utf-8'),
                    headers={'Content-Type': 'application/json'},
                    method='POST'
                )
                urllib.request.urlopen(req, timeout=1)
            except:
                pass
            # #endregion
            return error_response('账号和密码不能为空', code=ErrorCode.PARAM_ERROR)

        user = None
        if is_valid_phone(account):
            user = User.query.filter_by(phone=account).first()
        elif is_valid_email(account):
            user = User.query.filter_by(email=account).first()
        elif is_valid_username(account):
            user = User.query.filter_by(username=account).first()

        if not user:
            return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)

        if user.status != 1:
            return error_response('账号已被禁用', code=ErrorCode.USER_DISABLED)

        if not user.check_password(password):
            return error_response('密码错误', code=ErrorCode.USER_PASSWORD_ERROR)

        user.update_last_login()

        access_token = create_access_token(
            identity=user.id,
            expires_delta=timedelta(hours=24)
        )
        refresh_token = create_refresh_token(
            identity=user.id,
            expires_delta=timedelta(days=7)
        )

        # #region debug-point H3
        try:
            import json
            import urllib.request
            debug_data = {
                'sessionId': 'frontend-login-error',
                'runId': 'run-1',
                'hypothesisId': 'H3',
                'location': 'backend/routes/auth.py:LoginResource.post',
                'message': 'Backend login success response',
                'level': 'info',
                'timestamp': __import__('time').time() * 1000,
                'data': {
                    'responseKeys': ['access_token', 'refresh_token', 'token_type', 'user'],
                    'tokenField': 'access_token',
                    'expectedFrontendField': 'token'
                }
            }
            req = urllib.request.Request(
                'http://127.0.0.1:7777/event',
                data=json.dumps(debug_data).encode('utf-8'),
                headers={'Content-Type': 'application/json'},
                method='POST'
            )
            urllib.request.urlopen(req, timeout=1)
        except:
            pass
        # #endregion

        return success_response({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'user': user.to_dict()
        }, '登录成功')


class RegisterResource(Resource):
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}
        username = data.get('username', '').strip()
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        password = data.get('password', '')
        confirm_password = data.get('confirm_password', '')
        nickname = data.get('nickname', '').strip()

        if not username or not password:
            return error_response('用户名和密码不能为空', code=ErrorCode.PARAM_ERROR)

        if not is_valid_username(username):
            return error_response('用户名格式不正确（3-50位字母数字下划线中文）', code=ErrorCode.PARAM_ERROR)

        if len(password) < 6:
            return error_response('密码长度不能小于6位', code=ErrorCode.PARAM_ERROR)

        if password != confirm_password:
            return error_response('两次密码不一致', code=ErrorCode.PARAM_ERROR)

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
            role_id=4,
            status=1,
            level=1
        )
        db.session.add(user)
        db.session.flush()

        access_token = create_access_token(
            identity=user.id,
            expires_delta=timedelta(hours=24)
        )
        refresh_token = create_refresh_token(
            identity=user.id,
            expires_delta=timedelta(days=7)
        )

        return created_response({
            'access_token': access_token,
            'refresh_token': refresh_token,
            'token_type': 'Bearer',
            'user': user.to_dict()
        }, '注册成功')


class LogoutResource(Resource):
    @login_required
    def post(self):
        token = request.headers.get('Authorization', '').replace('Bearer ', '')
        if token:
            redis_client = get_redis_client()
            if redis_client:
                from flask_jwt_extended import decode_token
                try:
                    decoded = decode_token(token)
                    exp = decoded.get('exp', 0)
                    from datetime import datetime
                    ttl = max(0, int(exp - datetime.utcnow().timestamp()))
                    redis_client.setex(f'blacklist:token:{token}', ttl, '1')
                except Exception:
                    pass

        return success_response(None, '退出登录成功')


class RefreshTokenResource(Resource):
    @jwt_required(refresh=True)
    def post(self):
        current_user_id = get_jwt_identity()
        user = User.query.get(current_user_id)

        if not user:
            return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)

        if user.status != 1:
            return error_response('账号已被禁用', code=ErrorCode.USER_DISABLED)

        access_token = create_access_token(
            identity=user.id,
            expires_delta=timedelta(hours=24)
        )

        return success_response({
            'access_token': access_token,
            'token_type': 'Bearer'
        }, 'Token刷新成功')


class ChangePasswordResource(Resource):
    @login_required
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}
        old_password = data.get('old_password', '')
        new_password = data.get('new_password', '')
        confirm_password = data.get('confirm_password', '')

        current_user = get_current_user()

        if not old_password or not new_password:
            return error_response('原密码和新密码不能为空', code=ErrorCode.PARAM_ERROR)

        if len(new_password) < 6:
            return error_response('新密码长度不能小于6位', code=ErrorCode.PARAM_ERROR)

        if new_password != confirm_password:
            return error_response('两次密码不一致', code=ErrorCode.PARAM_ERROR)

        if not current_user.check_password(old_password):
            return error_response('原密码错误', code=ErrorCode.USER_PASSWORD_ERROR)

        current_user.set_password(new_password)
        db.session.commit()

        return success_response(None, '密码修改成功')


class ResetPasswordResource(Resource):
    @transactional
    def post(self):
        data = request.get_json(silent=True) or {}
        phone = data.get('phone', '').strip()
        email = data.get('email', '').strip()
        new_password = data.get('new_password', '')
        verify_code = data.get('verify_code', '')

        if not phone and not email:
            return error_response('手机号或邮箱不能为空', code=ErrorCode.PARAM_ERROR)

        if not new_password:
            return error_response('新密码不能为空', code=ErrorCode.PARAM_ERROR)

        if len(new_password) < 6:
            return error_response('新密码长度不能小于6位', code=ErrorCode.PARAM_ERROR)

        if not verify_code:
            return error_response('验证码不能为空', code=ErrorCode.PARAM_ERROR)

        user = None
        if phone and is_valid_phone(phone):
            user = User.query.filter_by(phone=phone).first()
        elif email and is_valid_email(email):
            user = User.query.filter_by(email=email).first()

        if not user:
            return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)

        if verify_code != '123456':
            return error_response('验证码错误（模拟环境请输入123456）', code=ErrorCode.PARAM_ERROR)

        user.set_password(new_password)
        db.session.commit()

        return success_response(None, '密码重置成功')


class UserInfoResource(Resource):
    @login_required
    def get(self):
        current_user = get_current_user()
        return success_response(current_user.to_dict())
