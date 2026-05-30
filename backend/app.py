import os
import logging
import logging.handlers
from datetime import datetime
from flask import Flask, jsonify, request
from flask_swagger_ui import get_swaggerui_blueprint
from apispec import APISpec
from apispec.ext.marshmallow import MarshmallowPlugin
from apispec_webframeworks.flask import FlaskPlugin
from config import config
from extensions import init_extensions, db
from utils.response import success_response, ErrorCode


def create_app(config_name=None):
    if config_name is None:
        config_name = os.getenv('FLASK_ENV', 'default')

    app = Flask(__name__)
    app.config.from_object(config[config_name])

    configure_logging(app)
    init_extensions(app)
    register_blueprints(app)
    configure_swagger(app)
    register_health_check(app)
    register_cli_commands(app)
    register_error_handlers(app)

    with app.app_context():
        try:
            db.create_all()
            app.logger.info('Database tables initialized')
        except Exception as e:
            if 'Unknown database' in str(e):
                from sqlalchemy import create_engine, text
                from urllib.parse import urlparse
                
                db_url = app.config['SQLALCHEMY_DATABASE_URI']
                parsed = urlparse(db_url)
                db_name = parsed.path[1:]
                
                base_url = db_url.replace(f'/{db_name}', '')
                engine = create_engine(base_url)
                with engine.connect() as conn:
                    conn.execute(text(f"CREATE DATABASE IF NOT EXISTS {db_name} CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci"))
                    conn.commit()
                engine.dispose()
                
                db.create_all()
                app.logger.info(f'Database {db_name} created and tables initialized')
            else:
                raise

    return app


def configure_logging(app):
    if not os.path.exists('logs'):
        os.makedirs('logs')

    log_level = logging.DEBUG if app.debug else logging.INFO
    app.logger.setLevel(log_level)

    file_handler = logging.handlers.RotatingFileHandler(
        'logs/app.log',
        maxBytes=10 * 1024 * 1024,
        backupCount=10,
        encoding='utf-8'
    )
    file_handler.setLevel(log_level)

    console_handler = logging.StreamHandler()
    console_handler.setLevel(log_level)

    formatter = logging.Formatter(
        '%(asctime)s - %(name)s - %(levelname)s - %(message)s',
        datefmt='%Y-%m-%d %H:%M:%S'
    )
    file_handler.setFormatter(formatter)
    console_handler.setFormatter(formatter)

    app.logger.handlers.clear()
    app.logger.addHandler(file_handler)
    app.logger.addHandler(console_handler)

    werkzeug_logger = logging.getLogger('werkzeug')
    werkzeug_logger.setLevel(logging.WARNING)

    sqlalchemy_logger = logging.getLogger('sqlalchemy')
    sqlalchemy_logger.setLevel(logging.WARNING if app.debug else logging.ERROR)

    app.logger.info(f'Logging configured, level: {logging.getLevelName(log_level)}')


def register_blueprints(app):
    from routes import api_bp as api_v1_bp
    app.register_blueprint(api_v1_bp)
    app.logger.info('API v1 blueprints registered')


def configure_swagger(app):
    SWAGGER_URL = '/api/docs'
    API_URL = '/api/swagger.json'

    swaggerui_blueprint = get_swaggerui_blueprint(
        SWAGGER_URL,
        API_URL,
        config={
            'app_name': 'Fresh Market API',
            'layout': 'StandaloneLayout',
            'docExpansion': 'list',
            'defaultModelsExpandDepth': -1,
            'defaultModelExpandDepth': 1
        }
    )
    app.register_blueprint(swaggerui_blueprint, url_prefix=SWAGGER_URL)

    spec = APISpec(
        title='Fresh Market API',
        version='1.0.0',
        openapi_version='3.0.3',
        info={
            'description': '生鲜市场后端API文档',
            'contact': {
                'name': 'API Support',
                'email': 'support@freshmarket.com'
            },
            'license': {
                'name': 'MIT'
            }
        },
        plugins=[
            FlaskPlugin(),
            MarshmallowPlugin()
        ],
        components={
            'securitySchemes': {
                'bearerAuth': {
                    'type': 'http',
                    'scheme': 'bearer',
                    'bearerFormat': 'JWT'
                }
            }
        }
    )

    @app.route('/api/swagger.json')
    def swagger_json():
        return jsonify(spec.to_dict())

    app.logger.info(f'Swagger UI available at {SWAGGER_URL}')


def register_health_check(app):
    @app.route('/health')
    def api_health():
        """
        健康检查接口
        ---
        get:
          description: 检查服务健康状态
          responses:
            200:
              description: 服务正常
        """
        from utils.response import success_response, make_api_response
        health_status = {
            'status': 'healthy',
            'service': 'fresh-market-api',
            'version': '1.0.0',
            'timestamp': datetime.now().strftime('%Y-%m-%d %H:%M:%S'),
            'database': 'unknown',
            'redis': 'unknown'
        }

        try:
            db.session.execute('SELECT 1')
            health_status['database'] = 'healthy'
        except Exception as e:
            health_status['database'] = 'unhealthy'
            health_status['database_error'] = str(e)

        try:
            from extensions import get_redis_client
            redis_client = get_redis_client()
            if redis_client and redis_client.ping():
                health_status['redis'] = 'healthy'
            else:
                health_status['redis'] = 'unhealthy'
        except Exception as e:
            health_status['redis'] = 'unhealthy'
            health_status['redis_error'] = str(e)

        return make_api_response(success_response(health_status))

    @app.route('/')
    def index():
        from utils.response import success_response, make_api_response
        return make_api_response(success_response({
            'name': 'Fresh Market Backend API',
            'version': '1.0.0',
            'docs': '/api/docs',
            'health': '/health',
            'api': '/api'
        }))


def register_cli_commands(app):
    @app.cli.command('init-db')
    def init_db():
        """初始化数据库表"""
        db.create_all()
        app.logger.info('Database initialized successfully')
        print('Database initialized successfully')

    @app.cli.command('drop-db')
    def drop_db():
        """删除所有数据库表"""
        if app.config['FLASK_ENV'] == 'production':
            app.logger.warning('Cannot drop database in production')
            print('Cannot drop database in production')
            return
        db.drop_all()
        app.logger.info('Database dropped successfully')
        print('Database dropped successfully')

    @app.cli.command('reset-db')
    def reset_db():
        """重置数据库（删除并重新创建）"""
        if app.config['FLASK_ENV'] == 'production':
            app.logger.warning('Cannot reset database in production')
            print('Cannot reset database in production')
            return
        db.drop_all()
        db.create_all()
        app.logger.info('Database reset successfully')
        print('Database reset successfully')

    @app.cli.command('create-admin')
    def create_admin():
        """创建管理员用户"""
        from models.user import User
        from utils.helpers import hash_password

        admin = User.query.filter_by(username='admin').first()
        if admin:
            print('Admin user already exists')
            return

        admin = User(
            username='admin',
            password=hash_password('admin123'),
            phone='13800000000',
            email='admin@freshmarket.com',
            nickname='超级管理员',
            role_id=1,
            status=1,
            level=4
        )
        db.session.add(admin)
        db.session.commit()
        app.logger.info('Admin user created successfully')
        print('Admin user created successfully (username: admin, password: admin123)')

    @app.cli.command('list-routes')
    def list_routes():
        """列出所有路由"""
        rules = []
        for rule in app.url_map.iter_rules():
            if rule.endpoint != 'static':
                methods = ','.join(sorted(rule.methods - {'OPTIONS', 'HEAD'}))
                rules.append({
                    'endpoint': rule.endpoint,
                    'methods': methods,
                    'url': str(rule)
                })

        rules.sort(key=lambda x: x['url'])
        for rule in rules:
            print(f"{rule['url']:50s} {rule['methods']:20s} {rule['endpoint']}")


def register_error_handlers(app):
    from utils.response import error_response, make_api_response

    @app.errorhandler(404)
    def not_found(error):
        app.logger.warning(f'404 Not Found: {request.url}')
        return make_api_response(error_response('请求的资源不存在', ErrorCode.NOT_FOUND))

    @app.errorhandler(405)
    def method_not_allowed(error):
        app.logger.warning(f'405 Method Not Allowed: {request.method} {request.url}')
        return make_api_response(error_response('请求方法不允许', ErrorCode.METHOD_NOT_ALLOWED))

    @app.errorhandler(500)
    def internal_server_error(error):
        app.logger.error(f'500 Internal Server Error: {error}', exc_info=True)
        return make_api_response(error_response('服务器内部错误', ErrorCode.INTERNAL_SERVER_ERROR))

    @app.errorhandler(Exception)
    def handle_exception(error):
        app.logger.error(f'Unhandled Exception: {error}', exc_info=True)
        return make_api_response(error_response(f'服务器错误: {str(error)}', ErrorCode.INTERNAL_SERVER_ERROR))

    app.logger.info('Error handlers registered')


app = create_app()

if __name__ == '__main__':
    host = os.getenv('HOST', '0.0.0.0')
    port = int(os.getenv('PORT', 5000))
    app.run(host=host, port=port, debug=app.config['DEBUG'])
