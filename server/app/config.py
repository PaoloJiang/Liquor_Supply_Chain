import os
from dotenv import load_dotenv

load_dotenv()

def parse_cors_origins():
    """解析CORS白名单配置"""
    origins = os.getenv('CORS_ORIGINS', '')
    if not origins:
        return []  # 空列表表示仅允许同源

    # 支持多种格式：逗号分隔、JSON数组
    if origins.startswith('['):
        import json
        try:
            return json.loads(origins)
        except:
            return []
    else:
        return [o.strip() for o in origins.split(',') if o.strip()]

class Config:
    DEBUG = os.getenv('DEBUG', 'True').lower() == 'true'

    # 安全检查：确保生产环境使用强密钥
    _secret_key = os.getenv('SECRET_KEY')
    if not _secret_key:
        if not DEBUG:
            raise ValueError("SECRET_KEY must be set in production environment")
        # 开发环境使用默认密钥但记录警告
        import warnings
        warnings.warn(
            "Using default SECRET_KEY in development mode. "
            "Set SECRET_KEY environment variable in production!",
            UserWarning
        )
        _secret_key = 'dev-only-secret-key-do-not-use-in-production'
    SECRET_KEY = _secret_key

    MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/liquor_supply_chain')
    JWT_EXPIRATION_HOURS = int(os.getenv('JWT_EXPIRATION_HOURS', 24))
    BCRYPT_LOG_ROUNDS = 12

    # CORS白名单配置 - 安全默认
    CORS_ORIGINS = parse_cors_origins()
    CORS_ALLOW_CREDENTIALS = True
    CORS_MAX_AGE = 3600  # 预检请求缓存时间

    ALGORITHM = 'HS256'
    
    # MongoDB连接池优化
    MONGO_MAX_POOL_SIZE = int(os.getenv('MONGO_MAX_POOL_SIZE', 100))
    MONGO_MIN_POOL_SIZE = int(os.getenv('MONGO_MIN_POOL_SIZE', 10))
    MONGO_CONNECT_TIMEOUT_MS = int(os.getenv('MONGO_CONNECT_TIMEOUT_MS', 5000))
    MONGO_SERVER_SELECTION_TIMEOUT_MS = int(os.getenv('MONGO_SERVER_SELECTION_TIMEOUT_MS', 5000))
    MONGO_SOCKET_TIMEOUT_MS = int(os.getenv('MONGO_SOCKET_TIMEOUT_MS', 30000))
    MONGO_MAX_IDLE_TIME_MS = int(os.getenv('MONGO_MAX_IDLE_TIME_MS', 30000))
    
    # Flask-Compress配置
    COMPRESS_ENABLED = True
    COMPRESS_LEVEL = 6
    COMPRESS_MIN_SIZE = 500
    COMPRESS_BR_LEVEL = 6
    
    # Redis缓存配置
    REDIS_ENABLED = os.getenv('REDIS_ENABLED', 'false').lower() == 'true'
    REDIS_HOST = os.getenv('REDIS_HOST', 'localhost')
    REDIS_PORT = int(os.getenv('REDIS_PORT', 6379))
    REDIS_DB = int(os.getenv('REDIS_DB', 0))
    REDIS_PASSWORD = os.getenv('REDIS_PASSWORD', None)
    REDIS_KEY_PREFIX = os.getenv('REDIS_KEY_PREFIX', 'liquor:')
    REDIS_SOCKET_TIMEOUT = int(os.getenv('REDIS_SOCKET_TIMEOUT', 5))
    REDIS_SOCKET_CONNECT_TIMEOUT = int(os.getenv('REDIS_SOCKET_CONNECT_TIMEOUT', 5))
    REDIS_DECODE_RESPONSES = True
    
    # 缓存过期时间（秒）
    CACHE_DEFAULT_TTL = int(os.getenv('CACHE_DEFAULT_TTL', 300))
    CACHE_FORECAST_TTL = int(os.getenv('CACHE_FORECAST_TTL', 3600))
    CACHE_SALES_STATS_TTL = int(os.getenv('CACHE_SALES_STATS_TTL', 1800))
    CACHE_PRODUCT_TTL = int(os.getenv('CACHE_PRODUCT_TTL', 600))

    # API Documentation (flask-smorest)
    API_TITLE = 'Liquor Supply Chain API'
    API_VERSION = '2.2'
    OPENAPI_VERSION = '3.0.0'
    OPENAPI_JSON_PATH = 'openapi.json'
    OPENAPI_URL_PREFIX = '/api/docs'
    OPENAPI_SWAGGER_UI_PATH = '/swagger'
    OPENAPI_SWAGGER_UI_URL = 'https://cdn.jsdelivr.net/npm/swagger-ui-dist/'
    OPENAPI_REDOC_PATH = '/redoc'
    OPENAPI_REDOC_URL = 'https://cdn.jsdelivr.net/npm/redoc-doc@next/bundles/redoc.standalone.js'


class DevelopmentConfig(Config):
    DEBUG = True
    REDIS_ENABLED = False


class ProductionConfig(Config):
    DEBUG = False
    COMPRESS_LEVEL = 9
    COMPRESS_BR_LEVEL = 11


config = {
    'development': DevelopmentConfig,
    'production': ProductionConfig,
    'default': DevelopmentConfig
}
