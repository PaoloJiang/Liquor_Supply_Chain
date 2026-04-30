"""
JWT Token 黑名单管理
用于实现登出后token失效功能
"""
import logging
from datetime import datetime, timedelta
from typing import Optional
from app.utils.redis_cache import redis_cache

logger = logging.getLogger(__name__)


class TokenBlacklist:
    """
    Token黑名单管理器
    使用Redis存储已撤销的token，实现登出功能
    """

    # 黑名单前缀
    PREFIX = "token:blacklist:"

    @classmethod
    def revoke_token(cls, jti: str, exp: datetime) -> bool:
        """
        将token加入黑名单

        Args:
            jti: JWT ID (唯一标识符)
            exp: token过期时间

        Returns:
            是否成功添加
        """
        try:
            # 计算剩余过期时间
            now = datetime.utcnow()
            if exp <= now:
                # Token已过期，无需加入黑名单
                return True

            ttl = int((exp - now).total_seconds())

            # 存储到Redis，键名为 jti，值为撤销时间
            key = f"{cls.PREFIX}{jti}"
            redis_cache.set(key, {
                'revoked_at': now.isoformat(),
                'exp': exp.isoformat()
            }, ttl=min(ttl, 86400))  # 最多保留1天

            logger.info(f"Token {jti} 已加入黑名单，TTL: {ttl}秒")
            return True

        except Exception as e:
            logger.error(f"Token撤销失败: {e}")
            return False

    @classmethod
    def is_revoked(cls, jti: str) -> bool:
        """
        检查token是否已被撤销

        Args:
            jti: JWT ID

        Returns:
            是否已被撤销
        """
        try:
            key = f"{cls.PREFIX}{jti}"
            return redis_cache.exists(key)

        except Exception as e:
            logger.error(f"检查token黑名单失败: {e}")
            # 出错时保守返回未撤销，允许请求继续
            return False

    @classmethod
    def cleanup_expired(cls) -> int:
        """
        清理过期的黑名单记录

        注意: Redis TTL会自动清理，这个方法主要用于内存缓存
        """
        try:
            count = redis_cache.delete_pattern(f"{cls.PREFIX}*")
            logger.info(f"清理了 {count} 条过期黑名单记录")
            return count
        except Exception as e:
            logger.error(f"清理黑名单失败: {e}")
            return 0
