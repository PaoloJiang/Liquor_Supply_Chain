"""
环境配置验证器
提供启动时的环境配置检查功能
"""
import os
import sys
import logging
from typing import Dict, List, Tuple
from pathlib import Path


class ConfigValidator:
    """配置验证器"""

    # 必需的环境变量
    REQUIRED_ENV_VARS = [
        'SECRET_KEY',
        'MONGO_URI'
    ]

    # 可选但推荐的环境变量
    RECOMMENDED_ENV_VARS = [
        'REDIS_HOST',
        'REDIS_PASSWORD',
        'CORS_ORIGINS',
        'JWT_EXPIRATION_HOURS'
    ]

    # 生产环境必需的安全配置
    PRODUCTION_REQUIREMENTS = {
        'SECRET_KEY': {
            'min_length': 32,
            'error_message': 'SECRET_KEY 长度必须至少为 32 个字符'
        },
        'DEBUG': {
            'allowed_values': ['False', 'false', '0', 'no'],
            'error_message': '生产环境必须设置 DEBUG=False'
        }
    }

    def __init__(self):
        self.warnings = []
        self.errors = []
        self.logger = logging.getLogger(__name__)

    def validate(self, strict: bool = False) -> Tuple[bool, List[str]]:
        """
        执行配置验证

        Args:
            strict: 是否启用严格模式（生产环境检查）

        Returns:
            (是否通过, 错误/警告列表)
        """
        self._check_required_vars()
        self._check_recommended_vars()
        self._check_config_values()

        if strict:
            self._check_production_requirements()

        # 记录日志
        for warning in self.warnings:
            self.logger.warning(f"配置警告: {warning}")

        for error in self.errors:
            self.logger.error(f"配置错误: {error}")

        return len(self.errors) == 0, self.errors + self.warnings

    def _check_required_vars(self):
        """检查必需的环境变量"""
        for var in self.REQUIRED_ENV_VARS:
            value = os.getenv(var)
            if not value:
                self.errors.append(f"缺少必需的环境变量: {var}")
            elif var == 'SECRET_KEY' and value == 'your-secret-key-change-in-production':
                self.errors.append(f"SECRET_KEY 使用了默认值，请修改为安全的密钥")

    def _check_recommended_vars(self):
        """检查推荐的环境变量"""
        for var in self.RECOMMENDED_ENV_VARS:
            if not os.getenv(var):
                self.warnings.append(f"未设置推荐的环境变量: {var}（可选但推荐）")

    def _check_config_values(self):
        """检查配置值"""
        # 检查 SECRET_KEY 长度
        secret_key = os.getenv('SECRET_KEY', '')
        if len(secret_key) > 0 and len(secret_key) < 32:
            self.warnings.append('SECRET_KEY 长度小于 32 个字符，建议使用更长的密钥')

        # 检查 CORS 配置
        cors_origins = os.getenv('CORS_ORIGINS', '')
        if '*' in cors_origins and not os.getenv('DEBUG', '').lower() in ['true', '1', 'yes']:
            self.warnings.append('CORS 允许所有来源 (*)，生产环境应配置具体的域名')

    def _check_production_requirements(self):
        """检查生产环境要求"""
        debug = os.getenv('DEBUG', 'True').lower()
        if debug in ['true', '1', 'yes']:
            self.errors.append('生产环境必须设置 DEBUG=False')

        secret_key = os.getenv('SECRET_KEY', '')
        if len(secret_key) < 32:
            self.errors.append('生产环境 SECRET_KEY 长度必须至少为 32 个字符')

    def get_missing_vars(self) -> List[str]:
        """获取缺失的必需环境变量"""
        return [var for var in self.REQUIRED_ENV_VARS if not os.getenv(var)]

    def get_config_report(self) -> Dict:
        """获取配置报告"""
        return {
            'required': {
                var: {
                    'set': bool(os.getenv(var)),
                    'value': os.getenv(var, '')[:10] + '...' if len(os.getenv(var, '')) > 10 else os.getenv(var, '')
                }
                for var in self.REQUIRED_ENV_VARS
            },
            'recommended': {
                var: bool(os.getenv(var))
                for var in self.RECOMMENDED_ENV_VARS
            },
            'warnings': self.warnings,
            'errors': self.errors
        }


def validate_environment(strict: bool = False) -> bool:
    """
    验证环境配置

    Args:
        strict: 是否启用严格模式

    Returns:
        配置是否有效
    """
    validator = ConfigValidator()
    is_valid, messages = validator.validate(strict)

    if not is_valid:
        print("❌ 配置验证失败:", file=sys.stderr)
        for msg in messages:
            print(f"  - {msg}", file=sys.stderr)
        return False

    if messages:
        print("⚠️  配置验证警告:")
        for msg in messages:
            print(f"  - {msg}")

    print("✅ 配置验证通过")
    return True


def validate_on_startup(strict: bool = False):
    """
    启动时验证装饰器

    Usage:
        @validate_on_startup()
        def create_app():
            ...
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            if not validate_environment(strict):
                if strict:
                    raise EnvironmentError("环境配置验证失败，无法启动应用")
                else:
                    print("警告: 环境配置存在问题，应用将继续启动...")

            return func(*args, **kwargs)
        return wrapper
    return decorator
