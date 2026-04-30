from flask import Blueprint, request
from app.services.auth_service import AuthService
from app.utils.api_response import APIResponse
from app.utils.rate_limiter import rate_limit_endpoint
from app.utils.validators import token_required

auth_bp = Blueprint('auth', __name__)

@auth_bp.route('/register', methods=['POST'])
@rate_limit_endpoint('register', max_requests=10, window=60)  # 注册限流
def register():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return APIResponse.error('用户名和密码不能为空', 400)

    AuthService.ensure_default_admin()

    try:
        user = AuthService.register(
            username=data['username'],
            email=data.get('email', ''),
            password=data['password'],
            role=data.get('role', 'staff'),
            full_name=data.get('full_name', ''),
            phone=data.get('phone', '')
        )
        return APIResponse.created(user, message='用户注册成功')
    except ValueError as e:
        return APIResponse.error(str(e), 400)

@auth_bp.route('/login', methods=['POST'])
@rate_limit_endpoint('login', max_requests=5, window=300)  # 登录限流（更严格）
def login():
    data = request.get_json()

    if not data or not data.get('username') or not data.get('password'):
        return APIResponse.error('用户名和密码不能为空', 400)

    try:
        result = AuthService.login(data['username'], data['password'])
        return APIResponse.success(result, message='登录成功')
    except ValueError as e:
        return APIResponse.error(str(e), 401)

@auth_bp.route('/me', methods=['GET'])
@token_required
def get_current_user():
    """获取当前登录用户信息"""
    from app.models.user import User

    user_data = request.user
    user_id = user_data.get('user_id')
    
    try:
        user = User.find_by_id(user_id)
        if user:
            # 移除敏感信息
            if 'password_hash' in user:
                del user['password_hash']
            if 'password' in user:
                del user['password']
            # 转换 ObjectId 为字符串
            if '_id' in user:
                user['user_id'] = str(user['_id'])
                del user['_id']
            return APIResponse.success(user, message='获取用户信息成功')
        else:
            return APIResponse.error('用户不存在', 404)
    except Exception as e:
        return APIResponse.error(str(e), 500)
