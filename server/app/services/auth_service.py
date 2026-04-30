import jwt
import os
import re
import secrets
import string
import logging
from datetime import datetime, timedelta
from app.config import Config
from app.models.user import User
from app.utils.password import hash_password, verify_password

logger = logging.getLogger(__name__)

class AuthService:
    # 登录安全配置
    MAX_LOGIN_ATTEMPTS = 5  # 最大登录尝试次数
    ACCOUNT_LOCK_DURATION = 30  # 账户锁定时间（分钟）
    MIN_LOGIN_DELAY = 0.05  # 最小登录延迟（秒）
    MAX_LOGIN_DELAY = 0.15  # 最大登录延迟（秒）
    @staticmethod
    def get_default_admin_credentials():
        """
        从环境变量获取管理员凭据，如果未设置则生成随机密码
        """
        admin_username = os.getenv('ADMIN_USERNAME', 'admin')
        admin_password = os.getenv('ADMIN_PASSWORD')

        if not admin_password:
            # 生产环境中必须设置密码
            if not Config.DEBUG:
                raise EnvironmentError(
                    "ADMIN_PASSWORD environment variable must be set in production. "
                    "Please set it before starting the application."
                )
            # 开发环境生成随机密码
            logger.warning("ADMIN_PASSWORD not set, generating random password for development")
            admin_password = AuthService.generate_random_password()

        return admin_username, admin_password

    @staticmethod
    def generate_random_password(length=16):
        """生成安全的随机密码"""
        alphabet = string.ascii_letters + string.digits + string.punctuation
        return ''.join(secrets.choice(alphabet) for _ in range(length))

    @staticmethod
    def ensure_default_admin():
        """
        确保存在默认管理员账户
        管理员凭据从环境变量获取，开发环境会生成随机密码
        """
        admin_username, admin_password = AuthService.get_default_admin_credentials()

        existing_admin = User.find_by_username(admin_username)
        if not existing_admin:
            password_hash = AuthService.hash_password(admin_password)
            User.create(
                username=admin_username,
                email='admin@liquor.com',
                password_hash=password_hash,
                role='admin',
                full_name='System Administrator',
                phone=''
            )
            # 仅在开发环境打印密码（但不记录密码值）
            if Config.DEBUG:
                logger.info(
                    f"Default admin user created.\n"
                    f"Username: {admin_username}\n"
                    f"Password: [随机生成，请查看控制台首次输出]\n"
                    f"⚠️ Please change this password after first login!"
                )
            else:
                logger.info(f"Default admin user '{admin_username}' created successfully")

    @staticmethod
    def hash_password(password):
        """Hash password using bcrypt."""
        return hash_password(password)

    @staticmethod
    def verify_password(password, password_hash):
        """Verify password using bcrypt."""
        return verify_password(password, password_hash)

    @staticmethod
    def generate_token(user):
        """生成JWT token"""
        payload = {
            'user_id': str(user['_id']),
            'username': user['username'],
            'role': user['role'],
            'exp': datetime.utcnow() + timedelta(hours=Config.JWT_EXPIRATION_HOURS)
        }
        return jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')

    @staticmethod
    def verify_token(token: str) -> dict:
        """
        验证JWT token

        Returns:
            token payload 或 None
        """
        try:
            payload = jwt.decode(
                token,
                Config.SECRET_KEY,
                algorithms=['HS256']
            )
            return payload
        except jwt.ExpiredSignatureError:
            raise ValueError('Token已过期')
        except jwt.InvalidTokenError:
            raise ValueError('无效的Token')

    @staticmethod
    def logout(token: str) -> bool:
        """
        登出 - 将token加入黑名单
        """
        from app.utils.jwt_blacklist import TokenBlacklist

        try:
            payload = jwt.decode(
                token,
                Config.SECRET_KEY,
                algorithms=['HS256'],
                options={'verify_exp': False}  # 不过期也能获取exp
            )

            jti = payload.get('jti')
            exp_timestamp = payload.get('exp')

            if not jti:
                # 如果没有jti，使用username和exp作为唯一标识
                jti = f"{payload.get('username')}_{exp_timestamp}"

            if exp_timestamp:
                exp = datetime.fromtimestamp(exp_timestamp)
                TokenBlacklist.revoke_token(jti, exp)

            logger.info(f"用户 {payload.get('username')} 已登出")
            return True

        except Exception as e:
            logger.error(f"登出失败: {e}")
            return False

    @staticmethod
    def register(username, email, password, role='staff', full_name='', phone=''):
        """
        用户注册
        包含密码强度验证
        """
        from app.utils.validators_enhanced import validate_password_strength

        # 验证用户名
        if len(username) < 3:
            raise ValueError('用户名至少3个字符')

        if len(username) > 50:
            raise ValueError('用户名最多50个字符')

        if not re.match(r'^[a-zA-Z0-9_-]+$', username):
            raise ValueError('用户名只能包含字母、数字、下划线和连字符')

        # 验证邮箱格式
        if not re.match(r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$', email):
            raise ValueError('邮箱格式不正确')

        # 验证密码强度
        password_valid, password_error = validate_password_strength(password)
        if not password_valid:
            raise ValueError(password_error)

        # 检查用户名是否已存在
        existing_user = User.find_by_username(username)
        if existing_user:
            raise ValueError('用户名已存在')

        # 检查邮箱是否已存在
        existing_email = User.find_by_email(email)
        if existing_email:
            raise ValueError('邮箱已被注册')

        # 创建用户
        password_hash = AuthService.hash_password(password)
        user = User.create(
            username=username,
            email=email,
            password_hash=password_hash,
            role=role,
            full_name=full_name,
            phone=phone
        )

        logger.info(f"新用户注册成功: {username}")

        return user

    @staticmethod
    def login(username, password):
        """
        用户登录
        包含账户锁定机制防止暴力破解
        """
        # 添加随机延迟防止时序攻击
        import time
        import random
        time.sleep(random.uniform(AuthService.MIN_LOGIN_DELAY, AuthService.MAX_LOGIN_DELAY))

        user = User.find_by_username(username)
        if not user:
            # 用户不存在，不透露信息
            raise ValueError('Invalid username or password')

        # 检查账户是否被锁定
        if User.is_locked(user['_id']):
            locked_until = user.get('locked_until')
            raise ValueError(f'账户已被锁定，请{int((locked_until - datetime.utcnow()).total_seconds() / 60) + 1}分钟后重试')

        if not user.get('is_active', True):
            raise ValueError('账户已被停用')

        # 验证密码
        if not AuthService.verify_password(password, user['password_hash']):
            # 密码错误，增加失败计数
            failed_attempts = user.get('failed_login_attempts', 0) + 1

            if failed_attempts >= AuthService.MAX_LOGIN_ATTEMPTS:
                # 锁定账户
                User.lock_account(user['_id'], duration_minutes=AuthService.ACCOUNT_LOCK_DURATION)
                logger.warning(
                    f"账户 {username} 因多次登录失败已被锁定{AuthService.ACCOUNT_LOCK_DURATION}分钟 "
                    f"(失败次数: {failed_attempts})"
                )
                raise ValueError(f'登录失败次数过多，账户已被锁定{AuthService.ACCOUNT_LOCK_DURATION}分钟')
            else:
                User.increment_failed_login(user['_id'])
                remaining = AuthService.MAX_LOGIN_ATTEMPTS - failed_attempts
                raise ValueError(f'用户名或密码错误，剩余尝试次数: {remaining}')

        # 登录成功，重置失败计数
        User.reset_failed_attempts(user['_id'])
        User.update_login_info(user['_id'])

        token = AuthService.generate_token(user)

        logger.info(f"用户 {username} 登录成功")

        return {
            'token': token,
            'user': {
                'user_id': str(user['_id']),
                'username': user['username'],
                'email': user['email'],
                'role': user['role'],
                'full_name': user.get('full_name', ''),
                'last_login': user.get('last_login')
            }
        }
