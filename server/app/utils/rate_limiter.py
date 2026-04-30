"""
速率限制工具
提供基于 IP 和用户的请求频率限制
"""
import time
from collections import defaultdict
from functools import wraps
from flask import request, jsonify
import threading


class RateLimiter:
    """基于内存的速率限制器"""

    def __init__(self):
        # 存储请求记录: {key: [timestamp1, timestamp2, ...]}
        self.requests = defaultdict(list)
        self.lock = threading.Lock()

    def _cleanup_old_requests(self, key: str, window: int):
        """清理过期的请求记录"""
        now = time.time()
        cutoff = now - window
        self.requests[key] = [t for t in self.requests[key] if t > cutoff]

    def is_allowed(self, key: str, max_requests: int, window: int) -> tuple[bool, int]:
        """
        检查是否允许请求

        Args:
            key: 限流键（通常是 IP 地址）
            max_requests: 时间窗口内允许的最大请求数
            window: 时间窗口大小（秒）

        Returns:
            (是否允许, 剩余请求数)
        """
        with self.lock:
            self._cleanup_old_requests(key, window)

            current_count = len(self.requests[key])

            if current_count >= max_requests:
                return False, 0

            self.requests[key].append(time.time())
            return True, max_requests - current_count - 1

    def get_remaining(self, key: str, max_requests: int, window: int) -> int:
        """获取剩余请求数"""
        with self.lock:
            self._cleanup_old_requests(key, window)
            current_count = len(self.requests[key])
            return max(0, max_requests - current_count)

    def reset(self, key: str):
        """重置指定键的计数"""
        with self.lock:
            if key in self.requests:
                del self.requests[key]

    def clear_all(self):
        """清空所有记录"""
        with self.lock:
            self.requests.clear()


# 全局限流器实例
rate_limiter = RateLimiter()


def get_client_ip() -> str:
    """获取客户端 IP 地址"""
    # 支持代理转发
    if 'X-Forwarded-For' in request.headers:
        ip = request.headers['X-Forwarded-For'].split(',')[0].strip()
    elif 'X-Real-IP' in request.headers:
        ip = request.headers['X-Real-IP']
    else:
        ip = request.remote_addr or '127.0.0.1'

    return ip


def rate_limit(max_requests: int = 100, window: int = 60,
               key_func: callable = None,
               message: str = "请求过于频繁，请稍后再试"):
    """
    速率限制装饰器

    Args:
        max_requests: 时间窗口内允许的最大请求数
        window: 时间窗口大小（秒）
        key_func: 自定义键生成函数，默认为 IP 地址
        message: 超过限制时的错误消息

    Returns:
        装饰器函数
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            # 生成限流键
            if key_func:
                key = key_func()
            else:
                key = get_client_ip()

            # 检查是否允许
            allowed, remaining = rate_limiter.is_allowed(key, max_requests, window)

            if not allowed:
                return jsonify({
                    'success': False,
                    'error': message,
                    'code': 'RATE_LIMIT_EXCEEDED',
                    'retry_after': window
                }), 429

            # 添加响应头
            response = f(*args, **kwargs)

            # 如果返回是元组 (response, status_code)
            if isinstance(response, tuple):
                resp, status = response
                if hasattr(resp, 'headers'):
                    resp.headers['X-RateLimit-Limit'] = str(max_requests)
                    resp.headers['X-RateLimit-Remaining'] = str(remaining)
                    resp.headers['X-RateLimit-Window'] = str(window)
                return resp, status

            # 如果返回是 Flask Response 对象
            if hasattr(response, 'headers'):
                response.headers['X-RateLimit-Limit'] = str(max_requests)
                response.headers['X-RateLimit-Remaining'] = str(remaining)
                response.headers['X-RateLimit-Window'] = str(window)

            return response

        return decorated
    return decorator


def rate_limit_by_user(max_requests: int = 200, window: int = 60):
    """
    基于用户的速率限制装饰器

    需要在请求上下文中获取用户信息
    """
    return rate_limit(
        max_requests=max_requests,
        window=window,
        key_func=lambda: request.headers.get('Authorization', '').replace('Bearer ', ''),
        message="您的请求过于频繁，请稍后再试"
    )


def rate_limit_endpoint(endpoint: str, max_requests: int = 10, window: int = 60):
    """
    特定端点的速率限制装饰器

    Args:
        endpoint: 端点名
        max_requests: 最大请求数
        window: 时间窗口
    """
    return rate_limit(
        max_requests=max_requests,
        window=window,
        key_func=lambda: f"{endpoint}:{get_client_ip()}",
        message=f"此操作请求过于频繁，请稍后再试"
    )
