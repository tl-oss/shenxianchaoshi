from functools import wraps
from typing import List, Union
from flask_jwt_extended import verify_jwt_in_request, get_jwt_identity, get_current_user
from flask import request
from utils.response import error_response, ErrorCode
from extensions import get_redis_client


def login_required(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        try:
            verify_jwt_in_request()
            current_user = get_current_user()
            if not current_user:
                return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)
            if current_user.status != 1:
                return error_response('账号已被禁用', code=ErrorCode.USER_DISABLED)
            redis_client = get_redis_client()
            if redis_client:
                token = request.headers.get('Authorization', '').replace('Bearer ', '')
                if redis_client.exists(f'blacklist:token:{token}'):
                    return error_response('Token已被吊销', code=ErrorCode.TOKEN_INVALID)
            return fn(*args, **kwargs)
        except Exception as e:
            return error_response(str(e), code=ErrorCode.UNAUTHORIZED)
    return wrapper


def role_required(role_codes: Union[str, List[str]]):
    if isinstance(role_codes, str):
        role_codes = [role_codes]
    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            current_user = get_current_user()
            if not current_user:
                return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)
            if not current_user.role:
                return error_response('权限不足', code=ErrorCode.PERMISSION_DENIED)
            if current_user.role.code == 'admin':
                return fn(*args, **kwargs)
            if current_user.role.code not in role_codes:
                return error_response('权限不足', code=ErrorCode.PERMISSION_DENIED)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def permission_required(permission_codes: Union[str, List[str]]):
    if isinstance(permission_codes, str):
        permission_codes = [permission_codes]
    def decorator(fn):
        @wraps(fn)
        @login_required
        def wrapper(*args, **kwargs):
            current_user = get_current_user()
            if not current_user:
                return error_response('用户不存在', code=ErrorCode.USER_NOT_FOUND)
            if not current_user.role:
                return error_response('权限不足', code=ErrorCode.PERMISSION_DENIED)
            if current_user.role.code == 'admin':
                return fn(*args, **kwargs)
            user_permissions = current_user.get_permissions()
            for perm_code in permission_codes:
                if perm_code not in user_permissions:
                    return error_response('权限不足', code=ErrorCode.PERMISSION_DENIED)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def admin_required(fn):
    @wraps(fn)
    @role_required('admin')
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


def merchant_required(fn):
    @wraps(fn)
    @role_required(['admin', 'merchant'])
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


def delivery_required(fn):
    @wraps(fn)
    @role_required(['admin', 'delivery'])
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


def customer_required(fn):
    @wraps(fn)
    @role_required(['admin', 'customer'])
    def wrapper(*args, **kwargs):
        return fn(*args, **kwargs)
    return wrapper


def rate_limit(limit_string: str, key_func=None):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            from extensions import limiter
            if key_func:
                limiter.limit(limit_string, key_func=key_func)(fn)
            else:
                limiter.limit(limit_string)(fn)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def cache_result(timeout: int = 300, key_prefix: str = ''):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            from utils.helpers import cache_get, cache_set
            import hashlib
            import json
            key_data = {
                'fn': fn.__name__,
                'args': str(args),
                'kwargs': kwargs,
                'path': request.path,
                'params': request.args.to_dict()
            }
            key_str = json.dumps(key_data, sort_keys=True, ensure_ascii=False)
            cache_key = f"{key_prefix}:{hashlib.md5(key_str.encode()).hexdigest()}"
            cached = cache_get(cache_key)
            if cached is not None:
                from utils.response import success_response
                return success_response(cached)
            result = fn(*args, **kwargs)
            # 处理返回值可能是元组 (data, status_code)
            if isinstance(result, tuple) and len(result) == 2:
                result_data, status_code = result
                if isinstance(result_data, dict) and result_data.get('code') == 200:
                    cache_set(cache_key, result_data.get('data'), timeout)
            return result
        return wrapper
    return decorator


def validate_request(schema):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            data = request.get_json(silent=True) or {}
            try:
                if hasattr(schema, 'load'):
                    validated_data = schema.load(data)
                else:
                    validated_data = data
                kwargs['validated_data'] = validated_data
            except Exception as e:
                return error_response(f'数据验证失败: {str(e)}', code=ErrorCode.VALIDATION_ERROR)
            return fn(*args, **kwargs)
        return wrapper
    return decorator


def transactional(fn):
    @wraps(fn)
    def wrapper(*args, **kwargs):
        from extensions import db
        try:
            result = fn(*args, **kwargs)
            db.session.commit()
            return result
        except Exception as e:
            db.session.rollback()
            raise e
    return wrapper


def log_operation(action: str, resource: str = ''):
    def decorator(fn):
        @wraps(fn)
        def wrapper(*args, **kwargs):
            from utils.helpers import get_client_ip
            import logging
            logger = logging.getLogger('operation')
            user_id = get_jwt_identity() if 'Authorization' in request.headers else None
            logger.info(f"Operation: {action}, Resource: {resource}, User: {user_id}, IP: {get_client_ip()}")
            return fn(*args, **kwargs)
        return wrapper
    return decorator
