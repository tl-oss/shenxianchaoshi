from flask_sqlalchemy import SQLAlchemy
from flask_jwt_extended import JWTManager
from flask_cors import CORS
from flask_migrate import Migrate
from flask_limiter import Limiter
from flask_limiter.util import get_remote_address
from flask_caching import Cache
import redis
from sqlalchemy.orm import DeclarativeBase
from datetime import datetime
from decimal import Decimal
from typing import Optional


class Base(DeclarativeBase):
    pass


db = SQLAlchemy(model_class=Base)
jwt = JWTManager()
cors = CORS()
migrate = Migrate()
cache = Cache()
limiter = Limiter(
    key_func=get_remote_address,
    default_limits=["100 per minute"]
)

redis_client: Optional[redis.Redis] = None


def init_extensions(app):
    db.init_app(app)
    jwt.init_app(app)
    cors.init_app(app, resources={
        r"/api/*": {
            "origins": app.config.get('CORS_ORIGINS', '*'),
            "supports_credentials": app.config.get('CORS_SUPPORTS_CREDENTIALS', True),
            "expose_headers": app.config.get('CORS_EXPOSE_HEADERS', [])
        }
    })
    migrate.init_app(app, db)
    cache.init_app(app)
    limiter.init_app(app)

    global redis_client
    try:
        redis_client = redis.from_url(
            app.config.get('REDIS_URL', 'redis://localhost:6379/0'),
            decode_responses=True,
            socket_connect_timeout=2,
            socket_timeout=2
        )
        redis_client.ping()
        app.logger.info('Redis connected successfully')
    except Exception as e:
        app.logger.warning(f'Redis connection failed: {e}')
        redis_client = None

    from utils.response import success_response, error_response

    @jwt.user_identity_loader
    def user_identity_loader(user):
        return user.id if hasattr(user, 'id') else user

    @jwt.user_lookup_loader
    def user_lookup_loader(jwt_header, jwt_data):
        from models.user import User
        identity = jwt_data['sub']
        return User.query.get(identity)

    @jwt.expired_token_loader
    def expired_token_loader(jwt_header, jwt_data):
        return error_response('Token已过期', code=401), 401

    @jwt.invalid_token_loader
    def invalid_token_loader(error):
        return error_response('无效的Token', code=401), 401

    @jwt.unauthorized_loader
    def unauthorized_loader(error):
        return error_response('缺少认证Token', code=401), 401

    @jwt.revoked_token_loader
    def revoked_token_loader(jwt_header, jwt_data):
        return error_response('Token已被吊销', code=401), 401

    @app.errorhandler(400)
    def bad_request(error):
        return error_response(f'请求参数错误: {str(error)}', code=400), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return error_response('未授权访问', code=401), 401

    @app.errorhandler(403)
    def forbidden(error):
        return error_response('权限不足', code=403), 403

    @app.errorhandler(404)
    def not_found(error):
        return error_response('资源不存在', code=404), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return error_response('请求方法不允许', code=405), 405

    @app.errorhandler(413)
    def request_entity_too_large(error):
        return error_response('请求体过大', code=413), 413

    @app.errorhandler(429)
    def too_many_requests(error):
        return error_response('请求过于频繁，请稍后再试', code=429), 429

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.error(f'Server Error: {str(error)}')
        return error_response('服务器内部错误', code=500), 500

    return app


def get_redis_client():
    return redis_client


class TimestampMixin:
    created_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow, nullable=False)

    def to_dict(self, include_timestamps=True):
        data = {}
        for column in self.__table__.columns:
            value = getattr(self, column.name)
            if value is not None:
                if isinstance(value, datetime):
                    data[column.name] = value.strftime('%Y-%m-%d %H:%M:%S')
                elif isinstance(value, Decimal):
                    data[column.name] = float(value)
                else:
                    data[column.name] = value
            else:
                data[column.name] = None
        if not include_timestamps:
            data.pop('created_at', None)
            data.pop('updated_at', None)
        return data
