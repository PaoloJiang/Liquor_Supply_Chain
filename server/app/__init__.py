from flask import Flask
from flask_cors import CORS
from flask_compress import Compress
from flask_smorest import Api
from app.config import Config
from app.utils.db import init_db
from app.utils.api_response import register_error_handlers, add_security_headers
from app.utils.monitoring import PerformanceMonitorMiddleware
from app.utils.decorators import admin_required

def create_app():
    app = Flask(__name__)
    app.config.from_object(Config)
    app.url_map.strict_slashes = False

    # 启用响应压缩
    Compress(app)

    # CORS安全配置
    cors_origins = Config.CORS_ORIGINS

    if not cors_origins:
        # 生产环境：必须配置CORS白名单，不允许开放为 *
        if not Config.DEBUG:
            raise ValueError(
                "CORS_ORIGINS must be configured in production! "
                "Set CORS_ORIGINS environment variable."
            )
        app.logger.warning("CORS open to all origins - development mode only")

    cors_config = {
        'resources': {r"/api/*": {
            'origins': cors_origins if cors_origins else '*',
            'supports_credentials': Config.CORS_ALLOW_CREDENTIALS,
            'methods': ['GET', 'POST', 'PUT', 'DELETE', 'PATCH', 'OPTIONS'],
            'allow_headers': ['Content-Type', 'Authorization', 'Accept-Encoding'],
            'max_age': Config.CORS_MAX_AGE
        }},
        'supports_credentials': Config.CORS_ALLOW_CREDENTIALS
    }

    CORS(app, **cors_config)

    if cors_origins and '*' not in cors_origins:
        app.logger.info(f"CORS configured with whitelist: {cors_origins}")
    elif cors_origins and '*' in cors_origins:
        app.logger.warning("CORS is open to all origins - not recommended for production")
    else:
        app.logger.warning("CORS origins not configured")

    # 初始化数据库
    init_db(app)
    
    # 初始化Redis缓存
    from app.utils.redis_cache import redis_cache
    if redis_cache.is_enabled:
        app.logger.info("Redis缓存已初始化")
    else:
        app.logger.info("使用内存缓存模式")

    # 注册蓝图
    from app.routes.auth import auth_bp
    from app.routes.users import users_bp
    from app.routes.products import products_bp
    from app.routes.inventory import inventory_bp
    from app.routes.sales import sales_bp
    from app.routes.forecasts import forecasts_bp
    from app.routes.suppliers import suppliers_bp
    from app.routes.customers import customers_bp
    from app.routes.activity_logs import activity_logs_bp
    from app.routes.data import data_bp
    from app.routes.warehouse import warehouse_bp
    from app.routes.transfer import transfer_bp
    from app.routes.ml import ml_bp
    from app.routes.config import config_bp
    from app.routes.purchase import purchase_bp
    from app.routes.dashboard import dashboard_bp

    app.register_blueprint(auth_bp, url_prefix='/api/auth')
    app.register_blueprint(users_bp, url_prefix='/api/users')
    app.register_blueprint(products_bp, url_prefix='/api/products')
    app.register_blueprint(inventory_bp, url_prefix='/api/inventory')
    app.register_blueprint(sales_bp, url_prefix='/api/sales')
    app.register_blueprint(forecasts_bp, url_prefix='/api/forecasts')
    app.register_blueprint(suppliers_bp, url_prefix='/api/suppliers')
    app.register_blueprint(customers_bp, url_prefix='/api/customers')
    app.register_blueprint(activity_logs_bp, url_prefix='/api/activity-logs')
    app.register_blueprint(data_bp, url_prefix='/api/data')
    app.register_blueprint(warehouse_bp, url_prefix='/api/warehouses')
    app.register_blueprint(transfer_bp, url_prefix='/api/transfers')
    app.register_blueprint(ml_bp, url_prefix='/api/ml')
    app.register_blueprint(config_bp, url_prefix='/api/config')
    app.register_blueprint(purchase_bp, url_prefix='/api/purchase')
    app.register_blueprint(dashboard_bp, url_prefix='/api/dashboard')

    # 注册错误处理器
    register_error_handlers(app)

    # 添加安全响应头
    add_security_headers(app)

    # 性能监控中间件
    PerformanceMonitorMiddleware(app, slow_threshold=1.0)

    # 初始化 API 文档 (flask-smorest)
    app.config.update({
        'API_TITLE': Config.API_TITLE,
        'API_VERSION': Config.API_VERSION,
        'OPENAPI_VERSION': Config.OPENAPI_VERSION,
        'OPENAPI_JSON_PATH': Config.OPENAPI_JSON_PATH,
        'OPENAPI_URL_PREFIX': Config.OPENAPI_URL_PREFIX,
        'OPENAPI_SWAGGER_UI_PATH': Config.OPENAPI_SWAGGER_UI_PATH,
        'OPENAPI_SWAGGER_UI_URL': Config.OPENAPI_SWAGGER_UI_URL,
        'OPENAPI_REDOC_PATH': Config.OPENAPI_REDOC_PATH,
        'OPENAPI_REDOC_URL': Config.OPENAPI_REDOC_URL,
    })
    api = Api(app)

    # 路由
    @app.route('/')
    def index():
        return {'message': 'Liquor Supply Chain API', 'version': '2.2', 'endpoints': '/api/health'}

    @app.route('/api/health')
    def Health():
        from app.utils.monitoring import HealthChecker
        return HealthChecker.full_health_check()

    @app.route('/api/stats/performance')
    @admin_required
    def PerformanceStats():
        from app.utils.monitoring import performance_tracker
        return performance_tracker.get_stats()

    @app.route('/api/stats/cache')
    @admin_required
    def CacheStats():
        from app.utils.redis_cache import redis_cache, CacheStats
        return {
            'redis_enabled': redis_cache.is_enabled,
            'stats': CacheStats.get_stats()
        }

    return app
