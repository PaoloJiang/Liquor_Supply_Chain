"""
缓存管理模块
提供多层缓存机制：进程级缓存、TTL缓存、查询缓存
"""
from typing import Optional, Any, Dict, Callable
from datetime import datetime, timedelta
from threading import Lock
from functools import wraps
import hashlib
import json


class ModelCache:
    """
    进程级缓存 - 用于缓存模型文件等大型对象
    采用LRU策略，限制缓存大小
    """
    _cache: Dict[str, Any] = {}
    _access_order: list = []
    _lock = Lock()
    _max_size: int = 10
    
    @classmethod
    def get(cls, key: str) -> Optional[Any]:
        """获取缓存值"""
        with cls._lock:
            if key in cls._cache:
                cls._access_order.remove(key)
                cls._access_order.append(key)
                return cls._cache[key]
        return None
    
    @classmethod
    def set(cls, key: str, value: Any) -> None:
        """设置缓存值"""
        with cls._lock:
            if key in cls._cache:
                cls._access_order.remove(key)
            elif len(cls._cache) >= cls._max_size:
                oldest = cls._access_order.pop(0)
                del cls._cache[oldest]
            
            cls._cache[key] = value
            cls._access_order.append(key)
    
    @classmethod
    def has(cls, key: str) -> bool:
        """检查键是否存在"""
        with cls._lock:
            return key in cls._cache
    
    @classmethod
    def delete(cls, key: str) -> None:
        """删除缓存"""
        with cls._lock:
            if key in cls._cache:
                del cls._cache[key]
                cls._access_order.remove(key)
    
    @classmethod
    def clear(cls) -> None:
        """清空所有缓存"""
        with cls._lock:
            cls._cache.clear()
            cls._access_order.clear()
    
    @classmethod
    def size(cls) -> int:
        """返回缓存大小"""
        with cls._lock:
            return len(cls._cache)


class TTLCache:
    """
    TTL缓存 - 带过期时间的缓存
    适用于热点数据的短期缓存
    """
    _cache: Dict[str, tuple[Any, datetime]] = {}
    _lock = Lock()
    
    def __init__(self, ttl_seconds: int = 300, max_size: int = 1000):
        """
        初始化TTL缓存
        
        Args:
            ttl_seconds: 默认过期时间（秒）
            max_size: 最大缓存条目数
        """
        self._ttl = timedelta(seconds=ttl_seconds)
        self._max_size = max_size
    
    def get(self, key: str) -> Optional[Any]:
        """获取缓存值，未过期返回None"""
        with self._lock:
            if key in self._cache:
                value, expiry = self._cache[key]
                if datetime.utcnow() < expiry:
                    return value
                del self._cache[key]
        return None
    
    def set(self, key: str, value: Any, ttl_seconds: Optional[int] = None) -> None:
        """设置缓存值"""
        with self._lock:
            if ttl_seconds is not None:
                expiry = datetime.utcnow() + timedelta(seconds=ttl_seconds)
            else:
                expiry = datetime.utcnow() + self._ttl
            
            if len(self._cache) >= self._max_size:
                self._evict_oldest()
            
            self._cache[key] = (value, expiry)
    
    def _evict_oldest(self) -> None:
        """驱逐最老的缓存项"""
        if not self._cache:
            return
        
        oldest_key = min(
            self._cache.keys(),
            key=lambda k: self._cache[k][1]
        )
        del self._cache[oldest_key]
    
    def delete(self, key: str) -> bool:
        """删除缓存项"""
        with self._lock:
            if key in self._cache:
                del self._cache[key]
                return True
        return False
    
    def invalidate(self, pattern: Optional[str] = None) -> int:
        """
        使缓存失效
        
        Args:
            pattern: 可选的前缀模式，如 'product:' 将删除所有以 'product:' 开头的键
        
        Returns:
            删除的缓存项数量
        """
        with self._lock:
            if pattern is None:
                count = len(self._cache)
                self._cache.clear()
                return count
            
            keys_to_delete = [k for k in self._cache.keys() if k.startswith(pattern)]
            for key in keys_to_delete:
                del self._cache[key]
            return len(keys_to_delete)
    
    def cleanup(self) -> int:
        """
        清理过期缓存
        
        Returns:
            清理的缓存项数量
        """
        with self._lock:
            now = datetime.utcnow()
            keys_to_delete = [
                k for k, (_, expiry) in self._cache.items()
                if now >= expiry
            ]
            for key in keys_to_delete:
                del self._cache[key]
            return len(keys_to_delete)
    
    def size(self) -> int:
        """返回缓存大小"""
        with self._lock:
            return len(self._cache)
    
    def keys(self) -> list:
        """返回所有缓存键"""
        with self._lock:
            return list(self._cache.keys())


class QueryCache:
    """
    查询结果缓存 - 基于请求参数的缓存
    自动生成缓存键，支持函数装饰器
    """
    def __init__(self, ttl_seconds: int = 300):
        self._cache = TTLCache(ttl_seconds=ttl_seconds, max_size=500)
    
    def _generate_key(self, prefix: str, *args, **kwargs) -> str:
        """生成缓存键"""
        key_parts = [prefix]
        
        for arg in args:
            if arg is not None:
                key_parts.append(str(arg))
        
        for k, v in sorted(kwargs.items()):
            if v is not None:
                key_parts.append(f"{k}={v}")
        
        key_str = ":".join(key_parts)
        
        if len(key_str) > 200:
            key_hash = hashlib.md5(key_str.encode()).hexdigest()
            return f"{prefix}:hash:{key_hash}"
        
        return key_str
    
    def get_or_compute(
        self,
        key_prefix: str,
        compute_fn: Callable[[], Any],
        *args,
        ttl_seconds: Optional[int] = None,
        **kwargs
    ) -> Any:
        """
        获取缓存或计算并缓存结果
        
        Args:
            key_prefix: 缓存键前缀
            compute_fn: 计算函数
            *args, **kwargs: 计算函数的参数
            ttl_seconds: 可选的TTL覆盖
        
        Returns:
            缓存或计算的结果
        """
        cache_key = self._generate_key(key_prefix, *args, **kwargs)
        
        cached = self._cache.get(cache_key)
        if cached is not None:
            return cached
        
        result = compute_fn()
        
        if ttl_seconds is not None:
            self._cache.set(cache_key, result, ttl_seconds=ttl_seconds)
        else:
            self._cache.set(cache_key, result)
        
        return result
    
    def invalidate_pattern(self, pattern: str) -> int:
        """使匹配模式的缓存失效"""
        return self._cache.invalidate(pattern)
    
    def cleanup(self) -> int:
        """清理过期缓存"""
        return self._cache.cleanup()
    
    def clear(self) -> None:
        """清空所有查询缓存"""
        self._cache.invalidate()


def cached(
    cache: TTLCache,
    key_prefix: str,
    ttl_seconds: Optional[int] = None
):
    """
    函数缓存装饰器
    
    Args:
        cache: TTLCache实例
        key_prefix: 缓存键前缀
        ttl_seconds: 缓存过期时间
    
    Example:
        @cached(my_cache, "product", ttl_seconds=300)
        def get_product(product_id):
            return db.products.find_one({"_id": product_id})
    """
    def decorator(func):
        @wraps(func)
        def wrapper(*args, **kwargs):
            key_parts = [key_prefix, func.__name__]
            key_parts.extend(str(arg) for arg in args)
            key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
            cache_key = ":".join(key_parts)
            
            cached_value = cache.get(cache_key)
            if cached_value is not None:
                return cached_value
            
            result = func(*args, **kwargs)
            
            if ttl_seconds:
                cache.set(cache_key, result, ttl_seconds=ttl_seconds)
            else:
                cache.set(cache_key, result)
            
            return result
        return wrapper
    return decorator


# 全局缓存实例
model_cache = ModelCache()
default_ttl_cache = TTLCache(ttl_seconds=300, max_size=1000)
query_cache = QueryCache(ttl_seconds=300)


class CacheManager:
    """
    缓存管理器 - 统一管理所有缓存
    """
    def __init__(self):
        self.model = model_cache
        self.ttl = default_ttl_cache
        self.query = query_cache
    
    def invalidate_all(self) -> None:
        """使所有缓存失效"""
        self.model.clear()
        self.ttl.invalidate()
        self.query.clear()
    
    def cleanup_expired(self) -> Dict[str, int]:
        """清理过期缓存"""
        return {
            'ttl_cleaned': self.ttl.cleanup(),
            'query_cleaned': self.query.cleanup()
        }
    
    def get_stats(self) -> Dict[str, Any]:
        """获取缓存统计"""
        return {
            'model_cache_size': self.model.size(),
            'ttl_cache_size': self.ttl.size(),
            'ttl_cache_keys': self.ttl.keys()[:10],
            'query_cache_size': self.query._cache.size()
        }


cache_manager = CacheManager()
