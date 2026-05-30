import os
from datetime import timedelta
from dotenv import load_dotenv

load_dotenv()


class Config:
    SECRET_KEY = os.getenv('SECRET_KEY', 'dev-secret-key-change-in-production')
    FLASK_APP = os.getenv('FLASK_APP', 'app.py')
    FLASK_ENV = os.getenv('FLASK_ENV', 'development')
    DEBUG = FLASK_ENV == 'development'

    SQLALCHEMY_DATABASE_URI = os.getenv(
        'DATABASE_URL',
        'mysql+pymysql://root:password@localhost:3306/fresh_market?charset=utf8mb4'
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SQLALCHEMY_ENGINE_OPTIONS = {
        'pool_size': 10,
        'pool_recycle': 3600,
        'pool_pre_ping': True,
        'echo': DEBUG
    }

    JWT_SECRET_KEY = os.getenv('JWT_SECRET_KEY', 'jwt-secret-key-change-in-production')
    JWT_ACCESS_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_ACCESS_TOKEN_EXPIRES', 3600)))
    JWT_REFRESH_TOKEN_EXPIRES = timedelta(seconds=int(os.getenv('JWT_REFRESH_TOKEN_EXPIRES', 86400)))
    JWT_TOKEN_LOCATION = ['headers']
    JWT_HEADER_NAME = 'Authorization'
    JWT_HEADER_TYPE = 'Bearer'
    JWT_ERROR_MESSAGE_KEY = 'message'

    REDIS_URL = os.getenv('REDIS_URL', 'redis://localhost:6379/0')

    CORS_ORIGINS = '*'
    CORS_SUPPORTS_CREDENTIALS = True
    CORS_EXPOSE_HEADERS = ['Content-Disposition']

    UPLOAD_FOLDER = os.getenv('UPLOAD_FOLDER', 'uploads')
    MAX_CONTENT_LENGTH = int(os.getenv('MAX_CONTENT_LENGTH', 16 * 1024 * 1024))
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'webp'}

    SWAGGER_UI_DOC_EXPANSION = 'list'
    RESTPLUS_MASK_SWAGGER = False
    ERROR_404_HELP = False

    JSON_AS_ASCII = False
    JSON_SORT_KEYS = False
    JSONIFY_PRETTYPRINT_REGULAR = True

    PAGINATION_DEFAULT_PAGE = 1
    PAGINATION_DEFAULT_PER_PAGE = 20
    PAGINATION_MAX_PER_PAGE = 100

    BCRYPT_LOG_ROUNDS = 12

    CACHE_DEFAULT_TIMEOUT = 300
    CACHE_TYPE = 'RedisCache'
    CACHE_REDIS_URL = REDIS_URL

    RATELIMIT_STORAGE_URL = REDIS_URL
    RATELIMIT_HEADERS_ENABLED = True
    RATELIMIT_DEFAULT = '100 per minute'

    DEFAULT_DELIVERY_FEE = 5.00
    FREE_DELIVERY_AMOUNT = 50.00
    POINTS_PER_YUAN = 1
    POINTS_VALUE = 100
    WARNING_STOCK = 10
    EXPIRY_WARNING_DAYS = 7

    ORDER_STATUS = {
        1: '待付款',
        2: '待配送',
        3: '配送中',
        4: '已完成',
        5: '已取消',
        6: '已退款'
    }

    PAYMENT_STATUS = {
        0: '未支付',
        1: '已支付'
    }

    DELIVERY_STATUS = {
        1: '待接单',
        2: '待取货',
        3: '配送中',
        4: '已完成',
        5: '已取消'
    }

    COUPON_TYPE = {
        1: '满减券',
        2: '折扣券',
        3: '无门槛'
    }

    INVENTORY_TYPE = {
        1: '入库',
        2: '出库',
        3: '盘点',
        4: '损耗'
    }

    MEMBER_LEVEL = {
        1: '普通会员',
        2: '白银会员',
        3: '黄金会员',
        4: '钻石会员'
    }


class DevelopmentConfig(Config):
    DEBUG = True
    SQLALCHEMY_ECHO = True


class ProductionConfig(Config):
    DEBUG = False
    SQLALCHEMY_ECHO = False


class TestingConfig(Config):
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'testing': TestingConfig,
    'default': DevelopmentConfig
}
