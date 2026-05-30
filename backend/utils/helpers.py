import re
import os
import uuid
import bcrypt
import secrets
from datetime import datetime, timedelta
from typing import Any, Optional, Tuple, List
from werkzeug.utils import secure_filename
from flask import current_app, request
from extensions import get_redis_client


def hash_password(password: str) -> str:
    salt = bcrypt.gensalt(rounds=current_app.config.get('BCRYPT_LOG_ROUNDS', 12))
    return bcrypt.hashpw(password.encode('utf-8'), salt).decode('utf-8')


def verify_password(password: str, hashed_password: str) -> bool:
    try:
        return bcrypt.checkpw(password.encode('utf-8'), hashed_password.encode('utf-8'))
    except Exception:
        return False


def generate_token(prefix: str = '', length: int = 32) -> str:
    token = secrets.token_hex(length // 2)
    return f"{prefix}{token}" if prefix else token


def generate_order_no(user_id: int = 0) -> str:
    now = datetime.now()
    timestamp = now.strftime('%Y%m%d%H%M%S')
    random_str = str(uuid.uuid4().int)[:6]
    return f"FM{timestamp}{user_id:04d}{random_str}"


def generate_delivery_no() -> str:
    now = datetime.now()
    timestamp = now.strftime('%Y%m%d%H%M%S')
    random_str = secrets.randbelow(1000000)
    return f"DL{timestamp}{random_str:06d}"


def is_valid_phone(phone: str) -> bool:
    if not phone:
        return False
    pattern = r'^1[3-9]\d{9}$'
    return bool(re.match(pattern, phone))


def is_valid_email(email: str) -> bool:
    if not email:
        return False
    pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
    return bool(re.match(pattern, email))


def is_valid_username(username: str) -> bool:
    if not username or len(username) < 3 or len(username) > 50:
        return False
    pattern = r'^[a-zA-Z0-9_\u4e00-\u9fa5]+$'
    return bool(re.match(pattern, username))


def mask_phone(phone: str) -> str:
    if not phone or len(phone) != 11:
        return phone
    return phone[:3] + '****' + phone[7:]


def mask_email(email: str) -> str:
    if not email or '@' not in email:
        return email
    name, domain = email.split('@', 1)
    if len(name) <= 2:
        masked_name = name[0] + '*' * (len(name) - 1)
    else:
        masked_name = name[0] + '****' + name[-1]
    return f"{masked_name}@{domain}"


def format_decimal(value: Any, places: int = 2) -> float:
    try:
        return round(float(value), places)
    except (TypeError, ValueError):
        return 0.00


def format_datetime(dt: Optional[datetime], fmt: str = '%Y-%m-%d %H:%M:%S') -> str:
    if not dt:
        return ''
    return dt.strftime(fmt)


def format_date(dt: Optional[datetime], fmt: str = '%Y-%m-%d') -> str:
    if not dt:
        return ''
    return dt.strftime(fmt)


def get_pagination_params() -> Tuple[int, int]:
    page = request.args.get('page', current_app.config['PAGINATION_DEFAULT_PAGE'], type=int)
    per_page = request.args.get('per_page', current_app.config['PAGINATION_DEFAULT_PER_PAGE'], type=int)
    page = max(1, page)
    per_page = min(max(1, per_page), current_app.config['PAGINATION_MAX_PER_PAGE'])
    return page, per_page


def get_sort_params(default_sort: str = 'id', default_order: str = 'desc') -> Tuple[str, str]:
    sort = request.args.get('sort', default_sort, type=str)
    order = request.args.get('order', default_order, type=str).lower()
    if order not in ['asc', 'desc']:
        order = 'desc'
    return sort, order


def allowed_file(filename: str) -> bool:
    if '.' not in filename:
        return False
    ext = filename.rsplit('.', 1)[1].lower()
    return ext in current_app.config.get('ALLOWED_EXTENSIONS', {'png', 'jpg', 'jpeg', 'gif', 'webp'})


def save_upload_file(file, subfolder: str = '') -> Tuple[bool, str, str]:
    if not file or file.filename == '':
        return False, '', '没有选择文件'
    if not allowed_file(file.filename):
        return False, '', '不支持的文件类型'
    try:
        upload_folder = current_app.config['UPLOAD_FOLDER']
        if subfolder:
            target_folder = os.path.join(upload_folder, subfolder)
        else:
            target_folder = upload_folder
        os.makedirs(target_folder, exist_ok=True)
        original_filename = secure_filename(file.filename)
        ext = original_filename.rsplit('.', 1)[1].lower() if '.' in original_filename else ''
        new_filename = f"{uuid.uuid4().hex}.{ext}"
        filepath = os.path.join(target_folder, new_filename)
        file.save(filepath)
        relative_path = os.path.join(subfolder, new_filename) if subfolder else new_filename
        relative_path = relative_path.replace('\\', '/')
        return True, relative_path, ''
    except Exception as e:
        return False, '', f'文件保存失败: {str(e)}'


def delete_file(relative_path: str) -> bool:
    if not relative_path:
        return True
    try:
        upload_folder = current_app.config['UPLOAD_FOLDER']
        filepath = os.path.join(upload_folder, relative_path)
        if os.path.exists(filepath):
            os.remove(filepath)
        return True
    except Exception:
        return False


def cache_set(key: str, value: Any, timeout: int = 300) -> bool:
    try:
        redis_client = get_redis_client()
        if redis_client:
            import json
            redis_client.setex(key, timeout, json.dumps(value, ensure_ascii=False))
            return True
    except Exception:
        pass
    return False


def cache_get(key: str) -> Optional[Any]:
    try:
        redis_client = get_redis_client()
        if redis_client:
            import json
            data = redis_client.get(key)
            if data:
                return json.loads(data)
    except Exception:
        pass
    return None


def cache_delete(key: str) -> bool:
    try:
        redis_client = get_redis_client()
        if redis_client:
            redis_client.delete(key)
            return True
    except Exception:
        pass
    return False


def cache_delete_pattern(pattern: str) -> int:
    try:
        redis_client = get_redis_client()
        if redis_client:
            keys = redis_client.keys(pattern)
            if keys:
                return redis_client.delete(*keys)
    except Exception:
        pass
    return 0


def calculate_discount_price(original_price: float, discount: Optional[float] = None) -> float:
    if discount is None:
        return format_decimal(original_price)
    if 0 < discount < 1:
        return format_decimal(original_price * discount)
    if discount >= 1:
        return format_decimal(min(discount, original_price))
    return format_decimal(original_price)


def calculate_points(amount: float) -> int:
    points_per_yuan = current_app.config.get('POINTS_PER_YUAN', 1)
    return int(amount * points_per_yuan)


def calculate_coupon_discount(coupon, total_amount: float) -> float:
    if not coupon:
        return 0.00
    if total_amount < coupon.min_amount:
        return 0.00
    if coupon.type == 1:
        return format_decimal(min(coupon.value, total_amount))
    elif coupon.type == 2:
        return format_decimal(total_amount * (1 - coupon.value))
    elif coupon.type == 3:
        return format_decimal(min(coupon.value, total_amount))
    return 0.00


def calculate_delivery_fee(total_amount: float) -> float:
    free_amount = current_app.config.get('FREE_DELIVERY_AMOUNT', 50.00)
    if total_amount >= free_amount:
        return 0.00
    return current_app.config.get('DEFAULT_DELIVERY_FEE', 5.00)


def build_tree(data: List[dict], parent_id: int = 0, parent_key: str = 'parent_id', id_key: str = 'id') -> List[dict]:
    tree = []
    for item in data:
        if item.get(parent_key) == parent_id:
            children = build_tree(data, item.get(id_key), parent_key, id_key)
            if children:
                item['children'] = children
            tree.append(item)
    return tree


def get_client_ip() -> str:
    if request.headers.get('X-Forwarded-For'):
        return request.headers['X-Forwarded-For'].split(',')[0].strip()
    if request.headers.get('X-Real-IP'):
        return request.headers['X-Real-IP']
    return request.remote_addr or ''


def dict_filter_none(data: dict) -> dict:
    return {k: v for k, v in data.items() if v is not None}
