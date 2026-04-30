"""
Redis分布式缓存模块
提供高性能的分布式缓存功能
"""
import json
import logging
from typing import Optional, Any, Callable
from functools import wraps
from datetime import timedelta

logger = logging.getLogger(__name__)


class RedisCache:
    """
    Redis缓存管理器
    提供简单的缓存接口，支持字符串、JSON和对象序列化
    """
    
    _instance = None
    _client = None
    _enabled = False
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
        return cls._instance
    
    def __init__(self):
        if self._client is None:
            self._initialize()
    
    _lock = __import__('threading').Lock()
    
    def _initialize(self):
        """初始化Redis连接"""
        try:
            from app.config import Config
            
            if not Config.REDIS_ENABLED:
                logger.info("Redis缓存未启用，使用内存缓存替代")
                self._enabled = False
                return
            
            import redis
            from redis import ConnectionPool
            
            pool = ConnectionPool(
                host=Config.REDIS_HOST,
                port=Config.REDIS_PORT,
                db=Config.REDIS_DB,
                password=Config.REDIS_PASSWORD,
                socket_timeout=Config.REDIS_SOCKET_TIMEOUT,
                socket_connect_timeout=Config.REDIS_SOCKET_CONNECT_TIMEOUT,
                decode_responses=Config.REDIS_DECODE_RESPONSES,
                max_connections=50
            )
            
            self._client = redis.Redis(connection_pool=pool)
            self._client.ping()
            self._enabled = True
            logger.info(f"Redis缓存已启用: {Config.REDIS_HOST}:{Config.REDIS_PORT}")
            
        except ImportError:
            logger.warning("Redis模块未安装，使用内存缓存替代")
            self._enabled = False
        except Exception as e:
            logger.warning(f"Redis连接失败，使用内存缓存替代: {e}")
            self._enabled = False
    
    def get(self, key: str) -> Optional[Any]:
        """
        获取缓存值
        
        Args:
            key: 缓存键
        
        Returns:
            缓存值，如果不存在或过期返回None
        """
        if not self._enabled or not self._client:
            return None
        
        try:
            value = self._client.get(key)
            if value is None:
                return None
            
            try:
                return json.loads(value)
            except (json.JSONDecodeError, TypeError):
                return value
                
        except Exception as e:
            logger.error(f"Redis get错误: {key} - {e}")
            return None
    
    def set(self, key: str, value: Any, ttl: Optional[int] = None) -> bool:
        """
        设置缓存值
        
        Args:
            key: 缓存键
            value: 缓存值
            ttl: 过期时间（秒）
        
        Returns:
            是否设置成功
        """
        if not self._enabled or not self._client:
            return False
        
        try:
            if isinstance(value, (dict, list, tuple)):
                value = json.dumps(value, ensure_ascii=False, default=str)
            
            if ttl:
                self._client.setex(key, ttl, value)
            else:
                self._client.set(key, value)
            
            return True
            
        except Exception as e:
            logger.error(f"Redis set错误: {key} - {e}")
            return False
    
    def delete(self, key: str) -> bool:
        """删除缓存"""
        if not self._enabled or not self._client:
            return False
        
        try:
            self._client.delete(key)
            return True
        except Exception as e:
            logger.error(f"Redis delete错误: {key} - {e}")
            return False
    
    def exists(self, key: str) -> bool:
        """检查键是否存在"""
        if not self._enabled or not self._client:
            return False
        
        try:
            return bool(self._client.exists(key))
        except Exception as e:
            logger.error(f"Redis exists错误: {key} - {e}")
            return False
    
    def expire(self, key: str, ttl: int) -> bool:
        """设置过期时间"""
        if not self._enabled or not self._client:
            return False
        
        try:
            return bool(self._client.expire(key, ttl))
        except Exception as e:
            logger.error(f"Redis expire错误: {key} - {e}")
            return False
    
    def ttl(self, key: str) -> int:
        """获取剩余生存时间"""
        if not self._enabled or not self._client:
            return -1
        
        try:
            return self._client.ttl(key)
        except Exception as e:
            logger.error(f"Redis ttl错误: {key} - {e}")
            return -1
    
    def delete_pattern(self, pattern: str) -> int:
        """删除匹配模式的所有键"""
        if not self._enabled or not self._client:
            return 0
        
        try:
            keys = self._client.keys(pattern)
            if keys:
                return self._client.delete(*keys)
            return 0
        except Exception as e:
            logger.error(f"Redis delete_pattern错误: {pattern} - {e}")
            return 0
    
    def flush(self) -> bool:
        """清空所有缓存"""
        if not self._enabled or not self._client:
            return False
        
        try:
            self._client.flushdb()
            return True
        except Exception as e:
            logger.error(f"Redis flush错误: {e}")
            return False
    
    def increment(self, key: str, amount: int = 1) -> Optional[int]:
        """递增"""
        if not self._enabled or not self._client:
            return None
        
        try:
            return self._client.incrby(key, amount)
        except Exception as e:
            logger.error(f"Redis increment错误: {key} - {e}")
            return None
    
    def decrement(self, key: str, amount: int = 1) -> Optional[int]:
        """递减"""
        if not self._enabled or not self._client:
            return None
        
        try:
            return self._client.decrby(key, amount)
        except Exception as e:
            logger.error(f"Redis decrement错误: {key} - {e}")
            return None
    
    def get_many(self, keys: list) -> dict:
        """批量获取"""
        if not self._enabled or not self._client:
            return {}
        
        try:
            values = self._client.mget(keys)
            return {
                key: json.loads(val) if val else None 
                for key, val in zip(keys, values) if val
            }
        except Exception as e:
            logger.error(f"Redis get_many错误: {e}")
            return {}
    
    def set_many(self, mapping: dict, ttl: Optional[int] = None) -> bool:
        """批量设置"""
        if not self._enabled or not self._client:
            return False
        
        try:
            pipe = self._client.pipeline()
            for key, value in mapping.items():
                if isinstance(value, (dict, list, tuple)):
                    value = json.dumps(value, ensure_ascii=False, default=str)
                if ttl:
                    pipe.setex(key, ttl, value)
                else:
                    pipe.set(key, value)
            pipe.execute()
            return True
        except Exception as e:
            logger.error(f"Redis set_many错误: {e}")
            return False
    
    @property
    def is_enabled(self) -> bool:
        """检查是否启用"""
        return self._enabled


# 全局缓存实例
redis_cache = RedisCache()


def cached(
    key_prefix: str,
    ttl: Optional[int] = None,
    unless: Optional[Callable] = None
):
    """
    缓存装饰器
    
    Args:
        key_prefix: 缓存键前缀
        ttl: 过期时间（秒）
        unless: 条件函数，返回True时不缓存
    
    Example:
        @cached('product', ttl=600)
        def get_product(product_id):
            return db.products.find_one({'_id': product_id})
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            if unless and unless(*args, **kwargs):
                return func(*args, **kwargs)
            
            cache_key = f"{key_prefix}:{':'.join(str(arg) for arg in args)}"
            for k, v in sorted(kwargs.items()):
                cache_key += f":{k}={v}"
            
            cached_value = redis_cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            result = func(*args, **kwargs)
            
            if result is not None:
                redis_cache.set(cache_key, result, ttl)
            
            return result
        
        return wrapper
    return decorator


class CacheStats:
    """缓存统计"""
    
    _hits = 0
    _misses = 0
    _sets = 0
    
    @classmethod
    def record_hit(cls):
        cls._hits += 1
    
    @classmethod
    def record_miss(cls):
        cls._misses += 1
    
    @classmethod
    def record_set(cls):
        cls._sets += 1
    
    @classmethod
    def get_stats(cls) -> dict:
        total = cls._hits + cls._misses
        hit_rate = (cls._hits / total * 100) if total > 0 else 0
        
        return {
            'hits': cls._hits,
            'misses': cls._misses,
            'sets': cls._sets,
            'total_requests': total,
            'hit_rate': round(hit_rate, 2)
        }
    
    @classmethod
    def reset(cls):
        cls._hits = 0
        cls._misses = 0
        cls._sets = 0
