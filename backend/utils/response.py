from flask import jsonify
from typing import Any, Optional, Dict, List, Tuple
from flask import make_response


class ErrorCode:
    SUCCESS = 200
    CREATED = 201
    BAD_REQUEST = 400
    UNAUTHORIZED = 401
    FORBIDDEN = 403
    NOT_FOUND = 404
    METHOD_NOT_ALLOWED = 405
    CONFLICT = 409
    VALIDATION_ERROR = 422
    TOO_MANY_REQUESTS = 429
    INTERNAL_SERVER_ERROR = 500

    PARAM_ERROR = 10001
    AUTH_ERROR = 10002
    TOKEN_EXPIRED = 10003
    TOKEN_INVALID = 10004
    PERMISSION_DENIED = 10005

    USER_NOT_FOUND = 20001
    USER_ALREADY_EXISTS = 20002
    USER_PASSWORD_ERROR = 20003
    USER_DISABLED = 20004
    USER_NOT_LOGIN = 20005

    PRODUCT_NOT_FOUND = 30001
    PRODUCT_OUT_OF_STOCK = 30002
    PRODUCT_OFF_SHELF = 30003

    ORDER_NOT_FOUND = 40001
    ORDER_STATUS_ERROR = 40002
    ORDER_CANCEL_FAILED = 40003
    ORDER_PAY_FAILED = 40004

    INVENTORY_NOT_ENOUGH = 50001
    INVENTORY_LOG_NOT_FOUND = 50002

    DELIVERY_NOT_FOUND = 60001
    DELIVERY_STATUS_ERROR = 60002

    COUPON_NOT_FOUND = 70001
    COUPON_EXPIRED = 70002
    COUPON_USED = 70003
    COUPON_NOT_AVAILABLE = 70004

    CART_EMPTY = 80001
    CART_ITEM_NOT_FOUND = 80002

    UPLOAD_ERROR = 90001
    FILE_TOO_LARGE = 90002
    FILE_TYPE_ERROR = 90003

    SYSTEM_ERROR = 99999


ERROR_MESSAGES = {
    ErrorCode.SUCCESS: '操作成功',
    ErrorCode.CREATED: '创建成功',
    ErrorCode.BAD_REQUEST: '请求参数错误',
    ErrorCode.UNAUTHORIZED: '未授权访问',
    ErrorCode.FORBIDDEN: '权限不足',
    ErrorCode.NOT_FOUND: '资源不存在',
    ErrorCode.METHOD_NOT_ALLOWED: '请求方法不允许',
    ErrorCode.CONFLICT: '资源冲突',
    ErrorCode.VALIDATION_ERROR: '数据验证失败',
    ErrorCode.TOO_MANY_REQUESTS: '请求过于频繁',
    ErrorCode.INTERNAL_SERVER_ERROR: '服务器内部错误',

    ErrorCode.PARAM_ERROR: '参数错误',
    ErrorCode.AUTH_ERROR: '认证失败',
    ErrorCode.TOKEN_EXPIRED: 'Token已过期',
    ErrorCode.TOKEN_INVALID: 'Token无效',
    ErrorCode.PERMISSION_DENIED: '权限不足',

    ErrorCode.USER_NOT_FOUND: '用户不存在',
    ErrorCode.USER_ALREADY_EXISTS: '用户已存在',
    ErrorCode.USER_PASSWORD_ERROR: '密码错误',
    ErrorCode.USER_DISABLED: '账号已被禁用',
    ErrorCode.USER_NOT_LOGIN: '用户未登录',

    ErrorCode.PRODUCT_NOT_FOUND: '商品不存在',
    ErrorCode.PRODUCT_OUT_OF_STOCK: '商品库存不足',
    ErrorCode.PRODUCT_OFF_SHELF: '商品已下架',

    ErrorCode.ORDER_NOT_FOUND: '订单不存在',
    ErrorCode.ORDER_STATUS_ERROR: '订单状态错误',
    ErrorCode.ORDER_CANCEL_FAILED: '订单取消失败',
    ErrorCode.ORDER_PAY_FAILED: '订单支付失败',

    ErrorCode.INVENTORY_NOT_ENOUGH: '库存不足',
    ErrorCode.INVENTORY_LOG_NOT_FOUND: '库存记录不存在',

    ErrorCode.DELIVERY_NOT_FOUND: '配送记录不存在',
    ErrorCode.DELIVERY_STATUS_ERROR: '配送状态错误',

    ErrorCode.COUPON_NOT_FOUND: '优惠券不存在',
    ErrorCode.COUPON_EXPIRED: '优惠券已过期',
    ErrorCode.COUPON_USED: '优惠券已使用',
    ErrorCode.COUPON_NOT_AVAILABLE: '优惠券不可用',

    ErrorCode.CART_EMPTY: '购物车为空',
    ErrorCode.CART_ITEM_NOT_FOUND: '购物车商品不存在',

    ErrorCode.UPLOAD_ERROR: '上传失败',
    ErrorCode.FILE_TOO_LARGE: '文件过大',
    ErrorCode.FILE_TYPE_ERROR: '文件类型不支持',

    ErrorCode.SYSTEM_ERROR: '系统错误',
}


def success_response(data: Any = None, message: str = None, code: int = ErrorCode.SUCCESS) -> Tuple[Dict[str, Any], int]:
    response = {
        'code': code,
        'message': message or ERROR_MESSAGES.get(code, '操作成功'),
        'data': data
    }
    return response, 200


def error_response(message: str = None, code: int = ErrorCode.BAD_REQUEST, data: Any = None) -> Tuple[Dict[str, Any], int]:
    response = {
        'code': code,
        'message': message or ERROR_MESSAGES.get(code, '操作失败'),
        'data': data
    }
    status_code = 400
    if code in [ErrorCode.UNAUTHORIZED, ErrorCode.TOKEN_EXPIRED, ErrorCode.TOKEN_INVALID, ErrorCode.USER_NOT_LOGIN]:
        status_code = 401
    elif code in [ErrorCode.FORBIDDEN, ErrorCode.PERMISSION_DENIED, ErrorCode.USER_DISABLED]:
        status_code = 403
    elif code in [ErrorCode.NOT_FOUND, ErrorCode.USER_NOT_FOUND, ErrorCode.PRODUCT_NOT_FOUND, ErrorCode.ORDER_NOT_FOUND, ErrorCode.INVENTORY_LOG_NOT_FOUND, ErrorCode.DELIVERY_NOT_FOUND, ErrorCode.COUPON_NOT_FOUND, ErrorCode.CART_ITEM_NOT_FOUND]:
        status_code = 404
    elif code in [ErrorCode.CONFLICT, ErrorCode.USER_ALREADY_EXISTS]:
        status_code = 409
    elif code in [ErrorCode.TOO_MANY_REQUESTS]:
        status_code = 429
    elif code >= 500:
        status_code = 500
    return response, status_code


def paginate_response(items: List[Any], page: int, per_page: int, total: int, message: str = None) -> Tuple[Dict[str, Any], int]:
    data = {
        'items': items,
        'pagination': {
            'page': page,
            'per_page': per_page,
            'total': total,
            'pages': (total + per_page - 1) // per_page,
            'has_next': page * per_page < total,
            'has_prev': page > 1
        }
    }
    return success_response(data, message or ERROR_MESSAGES[ErrorCode.SUCCESS])


def created_response(data: Any = None, message: str = None) -> Tuple[Dict[str, Any], int]:
    return success_response(data, message or ERROR_MESSAGES[ErrorCode.CREATED], ErrorCode.CREATED)


def make_api_response(result: Tuple[Dict[str, Any], int]) -> Any:
    """
    将 (data, status_code) 元组转换为 Flask Response 对象
    用于 Flask 普通路由 (@app.route) 中
    """
    if isinstance(result, tuple) and len(result) == 2:
        data, status_code = result
        return jsonify(data), status_code
    return jsonify(result)


def json_response(data: Dict[str, Any], status_code: int = 200) -> Any:
    """
    直接返回 Flask Response 对象
    """
    return jsonify(data), status_code
