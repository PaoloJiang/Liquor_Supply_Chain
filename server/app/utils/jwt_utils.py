"""
JWT 工具函数
提供 JWT 令牌的创建、验证和刷新功能
"""
import os
import jwt
from datetime import datetime, timedelta
from typing import Optional, Dict
from functools import wraps
from flask import request, jsonify

class JWTManager:
    """JWT 管理器"""

    def __init__(self):
        # 从 Config 中获取密钥，而不是直接使用环境变量
        from app.config import Config
        self.secret_key = Config.SECRET_KEY
        self.algorithm = Config.ALGORITHM
        # 访问令牌过期时间（15分钟）
        self.access_token_expire = 15 * 60
        # 刷新令牌过期时间（7天）
        self.refresh_token_expire = 7 * 24 * 60 * 60

    def create_access_token(self, payload: Dict) -> str:
        """
        创建访问令牌

        Args:
            payload: 用户信息字典

        Returns:
            JWT 访问令牌字符串
        """
        token_payload = {
            **payload,
            'type': 'access',
            'exp': datetime.utcnow() + timedelta(seconds=self.access_token_expire),
            'iat': datetime.utcnow()
        }
        return jwt.encode(token_payload, self.secret_key, algorithm=self.algorithm)

    def create_refresh_token(self, payload: Dict) -> str:
        """
        创建刷新令牌

        Args:
            payload: 用户信息字典

        Returns:
            JWT 刷新令牌字符串
        """
        token_payload = {
            **payload,
            'type': 'refresh',
            'exp': datetime.utcnow() + timedelta(seconds=self.refresh_token_expire),
            'iat': datetime.utcnow()
        }
        return jwt.encode(token_payload, self.secret_key, algorithm=self.algorithm)

    def verify_token(self, token: str, token_type: str = 'access') -> Optional[Dict]:
        """
        验证 JWT 令牌

        Args:
            token: JWT 令牌字符串
            token_type: 令牌类型 ('access' 或 'refresh')

        Returns:
            解码后的 payload，验证失败返回 None
        """
        try:
            payload = jwt.decode(token, self.secret_key, algorithms=[self.algorithm])

            # 检查令牌类型
            if payload.get('type') != token_type:
                return None

            # 检查是否在黑名单
            from app.utils.jwt_blacklist import TokenBlacklist
            jti = payload.get('jti')
            if jti and TokenBlacklist.is_revoked(jti):
                return None

            return payload
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None

    def decode_token(self, token: str) -> Optional[Dict]:
        """
        解码令牌（不验证过期和黑名单）

        Args:
            token: JWT 令牌字符串

        Returns:
            解码后的 payload
        """
        try:
            return jwt.decode(token, self.secret_key, algorithms=[self.algorithm], options={'verify_exp': False})
        except Exception:
            return None


# 创建全局实例
jwt_manager = JWTManager()


def create_tokens(user_data: Dict) -> Dict:
    """
    为用户创建访问令牌和刷新令牌

    Args:
        user_data: 用户信息字典

    Returns:
        包含 access_token, refresh_token, expires_in 的字典
    """
    access_token = jwt_manager.create_access_token(user_data)
    refresh_token = jwt_manager.create_refresh_token(user_data)

    return {
        'access_token': access_token,
        'refresh_token': refresh_token,
        'token_type': 'Bearer',
        'expires_in': jwt_manager.access_token_expire
    }


def verify_access_token(token: str) -> Optional[Dict]:
    """验证访问令牌"""
    return jwt_manager.verify_token(token, 'access')


def verify_refresh_token(token: str) -> Optional[Dict]:
    """验证刷新令牌"""
    return jwt_manager.verify_token(token, 'refresh')


def refresh_access_token(refresh_token: str) -> Optional[Dict]:
    """
    使用刷新令牌获取新的访问令牌

    Args:
        refresh_token: 刷新令牌

    Returns:
        新的令牌对，如果刷新令牌无效返回 None
    """
    payload = verify_refresh_token(refresh_token)
    if not payload:
        return None

    # 创建新的令牌对
    user_data = {
        'user_id': payload.get('user_id'),
        'username': payload.get('username'),
        'role': payload.get('role')
    }

    return create_tokens(user_data)
