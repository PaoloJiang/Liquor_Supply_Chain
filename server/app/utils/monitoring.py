"""
性能监控模块
提供请求跟踪、函数计时和性能统计功能
"""
import time
import functools
import logging
from datetime import datetime, timedelta
from typing import Dict, List, Optional, Callable, Any
from collections import defaultdict
from threading import Lock
from flask import request, g


logger = logging.getLogger(__name__)


class PerformanceTracker:
    """
    性能跟踪器
    跟踪请求处理时间、数据库查询等性能指标
    """
    
    _instance = None
    _lock = Lock()
    
    def __new__(cls):
        if cls._instance is None:
            with cls._lock:
                if cls._instance is None:
                    cls._instance = super().__new__(cls)
                    cls._instance._init()
        return cls._instance
    
    def _init(self):
        self.request_times: Dict[str, List[float]] = defaultdict(list)
        self.slow_requests: List[Dict] = []
        self.db_query_times: Dict[str, List[float]] = defaultdict(list)
        self.max_history = 1000
        self.slow_threshold = 1.0
        self.query_threshold = 0.1
    
    def record_request(self, endpoint: str, method: str, duration: float, status_code: int):
        """记录请求信息"""
        with self._lock:
            key = f"{method}:{endpoint}"
            self.request_times[key].append(duration)
            
            if len(self.request_times[key]) > self.max_history:
                self.request_times[key] = self.request_times[key][-self.max_history:]
            
            if duration > self.slow_threshold:
                self.slow_requests.append({
                    'endpoint': endpoint,
                    'method': method,
                    'duration': duration,
                    'status_code': status_code,
                    'timestamp': datetime.utcnow().isoformat()
                })
                
                if len(self.slow_requests) > 100:
                    self.slow_requests = self.slow_requests[-100:]
    
    def record_db_query(self, operation: str, collection: str, duration: float):
        """记录数据库查询"""
        with self._lock:
            key = f"{operation}:{collection}"
            self.db_query_times[key].append(duration)
            
            if len(self.db_query_times[key]) > self.max_history:
                self.db_query_times[key] = self.db_query_times[key][-self.max_history:]
    
    def get_stats(self) -> Dict[str, Any]:
        """获取性能统计"""
        with self._lock:
            stats = {
                'endpoints': {},
                'slow_requests': len(self.slow_requests),
                'slow_request_details': self.slow_requests[-10:],
                'db_queries': {}
            }
            
            for key, times in self.request_times.items():
                if times:
                    stats['endpoints'][key] = {
                        'count': len(times),
                        'avg': sum(times) / len(times),
                        'min': min(times),
                        'max': max(times),
                        'p95': self._percentile(times, 0.95),
                        'p99': self._percentile(times, 0.99)
                    }
            
            for key, times in self.db_query_times.items():
                if times:
                    stats['db_queries'][key] = {
                        'count': len(times),
                        'avg': sum(times) / len(times),
                        'max': max(times)
                    }
            
            return stats
    
    def _percentile(self, data: List[float], percentile: float) -> float:
        """计算百分位数"""
        if not data:
            return 0.0
        sorted_data = sorted(data)
        index = int(len(sorted_data) * percentile)
        return sorted_data[min(index, len(sorted_data) - 1)]
    
    def reset(self):
        """重置统计数据"""
        with self._lock:
            self.request_times.clear()
            self.slow_requests.clear()
            self.db_query_times.clear()


performance_tracker = PerformanceTracker()


class RequestTimer:
    """请求计时器"""
    
    def __init__(self):
        self.start_time: Optional[float] = None
        self.end_time: Optional[float] = None
        self.db_queries: List[Dict] = []
    
    def start(self):
        self.start_time = time.time()
        g.request_timer = self
    
    def stop(self):
        self.end_time = time.time()
        return self.duration
    
    @property
    def duration(self) -> float:
        if self.start_time is None:
            return 0.0
        end = self.end_time or time.time()
        return end - self.start_time
    
    def add_db_query(self, operation: str, collection: str, duration: float):
        self.db_queries.append({
            'operation': operation,
            'collection': collection,
            'duration': duration
        })
    
    def to_dict(self) -> Dict:
        return {
            'total_duration': self.duration,
            'db_queries': self.db_queries,
            'db_duration': sum(q['duration'] for q in self.db_queries)
        }


def timed(metric_name: str = None, log_result: bool = False):
    """
    函数计时装饰器
    
    Args:
        metric_name: 指标名称
        log_result: 是否记录返回值
    
    Example:
        @timed("expensive_operation")
        def expensive_function():
            pass
    """
    def decorator(func: Callable) -> Callable:
        name = metric_name or f"{func.__module__}.{func.__name__}"
        
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                
                if duration > 0.5:
                    logger.warning(f"{name} 执行时间较长: {duration:.3f}s")
                else:
                    logger.debug(f"{name} 执行完成: {duration:.3f}s")
                
                return result
            except Exception as e:
                duration = time.time() - start_time
                logger.error(f"{name} 执行失败 (耗时: {duration:.3f}s): {str(e)}")
                raise
        
        return wrapper
    return decorator


def track_db_query(operation: str, collection: str):
    """
    数据库查询跟踪装饰器
    
    Example:
        @track_db_query("find", "products")
        def get_products():
            return db.products.find()
    """
    def decorator(func: Callable) -> Callable:
        @functools.wraps(func)
        def wrapper(*args, **kwargs):
            start_time = time.time()
            try:
                result = func(*args, **kwargs)
                duration = time.time() - start_time
                
                if hasattr(g, 'request_timer'):
                    g.request_timer.add_db_query(operation, collection, duration)
                
                performance_tracker.record_db_query(operation, collection, duration)
                
                if duration > 0.1:
                    logger.warning(
                        f"慢查询 detected: {operation} on {collection} took {duration:.3f}s"
                    )
                
                return result
            except Exception:
                duration = time.time() - start_time
                performance_tracker.record_db_query(operation, collection, duration)
                raise
        
        return wrapper
    return decorator


class PerformanceMonitorMiddleware:
    """性能监控中间件"""
    
    def __init__(self, app=None, slow_threshold: float = 1.0):
        self.app = app
        self.slow_threshold = slow_threshold
        
        if app is not None:
            self.init_app(app)
    
    def init_app(self, app):
        self.app = app
        
        @app.before_request
        def before_request():
            g.request_start_time = time.time()
        
        @app.after_request
        def after_request(response):
            if hasattr(g, 'request_start_time'):
                duration = time.time() - g.request_start_time
                
                performance_tracker.record_request(
                    endpoint=request.path,
                    method=request.method,
                    duration=duration,
                    status_code=response.status_code
                )
                
                if duration > self.slow_threshold:
                    logger.warning(
                        f"慢请求: {request.method} {request.path} "
                        f"耗时 {duration:.3f}s, 状态码: {response.status_code}"
                    )
            
            return response
        
        @app.teardown_request
        def teardown_request(exception=None):
            if exception:
                duration = time.time() - g.get('request_start_time', time.time())
                logger.error(
                    f"请求异常: {request.method} {request.path} "
                    f"耗时 {duration:.3f}s, 错误: {str(exception)}"
                )


class CacheStats:
    """缓存统计"""
    
    _stats: Dict[str, Dict] = defaultdict(lambda: {
        'hits': 0,
        'misses': 0,
        'total_time': 0.0
    })
    _lock = Lock()
    
    @classmethod
    def record_hit(cls, cache_name: str, duration: float):
        with cls._lock:
            cls._stats[cache_name]['hits'] += 1
            cls._stats[cache_name]['total_time'] += duration
    
    @classmethod
    def record_miss(cls, cache_name: str, duration: float):
        with cls._lock:
            cls._stats[cache_name]['misses'] += 1
            cls._stats[cache_name]['total_time'] += duration
    
    @classmethod
    def get_stats(cls) -> Dict[str, Any]:
        with cls._lock:
            result = {}
            for name, stats in cls._stats.items():
                total = stats['hits'] + stats['misses']
                hit_rate = stats['hits'] / total if total > 0 else 0
                
                result[name] = {
                    'hits': stats['hits'],
                    'misses': stats['misses'],
                    'total': total,
                    'hit_rate': round(hit_rate * 100, 2),
                    'avg_time': stats['total_time'] / total if total > 0 else 0
                }
            
            return result
    
    @classmethod
    def reset(cls):
        with cls._lock:
            cls._stats.clear()


class HealthChecker:
    """健康检查"""
    
    @staticmethod
    def check_database() -> Dict[str, Any]:
        """检查数据库连接"""
        try:
            from app.utils.db import get_db
            db = get_db()
            
            start = time.time()
            db.command('ping')
            duration = time.time() - start
            
            return {
                'status': 'healthy',
                'duration_ms': round(duration * 1000, 2),
                'message': 'Database connection successful'
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'message': 'Database connection failed'
            }
    
    @staticmethod
    def check_cache() -> Dict[str, Any]:
        """检查缓存状态"""
        try:
            from app.utils.cache import cache_manager
            
            stats = cache_manager.get_stats()
            cache_stats = CacheStats.get_stats()
            
            return {
                'status': 'healthy',
                'cache_stats': cache_stats,
                'manager_stats': stats,
                'message': 'Cache system operational'
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'message': 'Cache system check failed'
            }
    
    @staticmethod
    def check_models() -> Dict[str, Any]:
        """检查ML模型"""
        try:
            from app.services.ml_service import MLService
            
            loaded = MLService.load_models()
            
            return {
                'status': 'healthy' if loaded else 'not_trained',
                'models_loaded': loaded,
                'message': 'ML models loaded' if loaded else 'ML models not trained'
            }
        except Exception as e:
            return {
                'status': 'unhealthy',
                'error': str(e),
                'message': 'ML model check failed'
            }
    
    @classmethod
    def full_health_check(cls) -> Dict[str, Any]:
        """完整健康检查"""
        checks = {
            'database': cls.check_database(),
            'cache': cls.check_cache(),
            'models': cls.check_models(),
            'performance': performance_tracker.get_stats()
        }
        
        all_healthy = all(
            check.get('status') == 'healthy'
            for name, check in checks.items()
            if name != 'performance'
        )
        
        return {
            'status': 'healthy' if all_healthy else 'degraded',
            'checks': checks,
            'timestamp': datetime.utcnow().isoformat()
        }
