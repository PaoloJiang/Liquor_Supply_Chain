from flask import Blueprint, request
from app.models.user import User
from app.models.role import Role, Permission, Resource, ROLE_PERMISSIONS, ROLE_DESCRIPTIONS
from app.utils.rbac import token_required, admin_required, permission_required
from app.utils.validators import validate_object_id
from app.utils.api_response import APIResponse

users_bp = Blueprint('users', __name__)


@users_bp.route('/', methods=['GET'])
@token_required
@permission_required(Resource.USERS, Permission.VIEW)
def get_users():
    try:
        skip = int(request.args.get('skip', 0))
        limit = min(int(request.args.get('limit', 20)), 100)
        role = request.args.get('role')
        is_active = request.args.get('is_active')
        search = request.args.get('search')
        sort_by = request.args.get('sort_by', 'created_at')
        sort_order = -1 if request.args.get('sort_order', 'desc') == 'desc' else 1

        if is_active is not None:
            is_active = is_active.lower() == 'true'

        users = User.find_all(
            skip=skip,
            limit=limit,
            role=role,
            is_active=is_active,
            search=search,
            sort_by=sort_by,
            sort_order=sort_order
        )

        total = User.count(role=role, is_active=is_active, search=search)

        safe_users = []
        for u in users:
            safe_users.append({
                '_id': u.get('_id'),
                'username': u.get('username'),
                'email': u.get('email'),
                'role': u.get('role'),
                'full_name': u.get('full_name'),
                'phone': u.get('phone'),
                'department': u.get('department'),
                'employee_id': u.get('employee_id'),
                'is_active': u.get('is_active', True),
                'is_verified': u.get('is_verified', False),
                'created_at': u.get('created_at'),
                'last_login': u.get('last_login'),
                'login_count': u.get('login_count', 0)
            })

        return APIResponse.paginated_v2(
            items=safe_users,
            total=total,
            skip=skip,
            limit=limit,
            message='查询成功'
        )
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/<user_id>', methods=['GET'])
@token_required
@permission_required(Resource.USERS, Permission.VIEW)
def get_user(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return APIResponse.error('无效的用户ID', 400)

        user = User.find_by_id(object_id)
        if not user:
            return APIResponse.error('用户不存在', 404)

        safe_user = {
            '_id': user.get('_id'),
            'username': user.get('username'),
            'email': user.get('email'),
            'role': user.get('role'),
            'full_name': user.get('full_name'),
            'phone': user.get('phone'),
            'department': user.get('department'),
            'employee_id': user.get('employee_id'),
            'is_active': user.get('is_active', True),
            'is_verified': user.get('is_verified', False),
            'created_at': user.get('created_at'),
            'updated_at': user.get('updated_at'),
            'last_login': user.get('last_login'),
            'login_count': user.get('login_count', 0),
            'password_changed_at': user.get('password_changed_at')
        }

        return APIResponse.success(safe_user, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/', methods=['POST'])
@admin_required
def create_user():
    try:
        data = request.get_json()

        required_fields = ['username', 'password']
        for field in required_fields:
            if not data.get(field):
                return APIResponse.error(f'{field} 不能为空', 400)

        if data.get('role') and data['role'] not in Role.ROLES:
            return APIResponse.error(f'无效的角色。必须为以下之一: {", ".join(Role.ROLES)}', 400)

        user = User.create(
            username=data['username'],
            email=data.get('email', ''),
            password=data['password'],
            role=data.get('role', 'staff'),
            full_name=data.get('full_name', ''),
            phone=data.get('phone', ''),
            department=data.get('department', ''),
            employee_id=data.get('employee_id', '')
        )

        return APIResponse.created(user, message='用户创建成功')
    except ValueError as e:
        return APIResponse.error(str(e), 400)
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/<user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return APIResponse.error('无效的用户ID', 400)

        data = request.get_json()
        if not data:
            return APIResponse.error('未提供更新数据', 400)

        if data.get('role') and data['role'] not in Role.ROLES:
            return APIResponse.error(f'无效的角色。必须为以下之一: {", ".join(Role.ROLES)}', 400)

        user = User.update(object_id, data)
        if not user:
            return APIResponse.error('用户不存在', 404)

        return APIResponse.success(message='用户更新成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/<user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return APIResponse.error('无效的用户ID', 400)

        user = User.find_by_id(object_id)
        if not user:
            return APIResponse.error('用户不存在', 404)

        if user.get('role') == 'admin':
            return APIResponse.error('不能删除管理员用户', 400)

        User.delete(object_id)
        return APIResponse.success(message='用户删除成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/<user_id>/reset-password', methods=['POST'])
@admin_required
def reset_password(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return APIResponse.error('无效的用户ID', 400)

        data = request.get_json()
        new_password = data.get('new_password')
        if not new_password or len(new_password) < 6:
            return APIResponse.error('密码长度至少为6个字符', 400)

        user = User.find_by_id(object_id)
        if not user:
            return APIResponse.error('用户不存在', 404)

        User.reset_password(object_id, new_password)
        return APIResponse.success(message='密码重置成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/<user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return APIResponse.error('无效的用户ID', 400)

        user = User.find_by_id(object_id)
        if not user:
            return APIResponse.error('用户不存在', 404)

        if user.get('role') == 'admin':
            return APIResponse.error('不能禁用管理员用户', 400)

        new_status = not user.get('is_active', True)
        User.update(object_id, {'is_active': new_status})
        return APIResponse.success({
            'message': f'用户{"启用" if new_status else "禁用"}成功',
            'is_active': new_status
        }, message='状态更新成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/<user_id>/login-history', methods=['GET'])
@token_required
def get_login_history(user_id):
    try:
        current_user_id = request.user.get('user_id')
        user_role = request.user.get('role')

        if user_id != current_user_id and user_role != 'admin':
            return APIResponse.error('无权限访问', 403)

        object_id = validate_object_id(user_id)
        if not object_id:
            return APIResponse.error('无效的用户ID', 400)

        limit = min(int(request.args.get('limit', 20)), 50)
        history = User.get_login_history(object_id, limit=limit)

        return APIResponse.success({'history': history}, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/roles', methods=['GET'])
@token_required
def get_roles():
    try:
        roles_info = []
        for role_name in Role.ROLES:
            roles_info.append({
                'name': role_name,
                'description': ROLE_DESCRIPTIONS.get(role_name, ''),
                'permissions': ROLE_PERMISSIONS.get(role_name, {})
            })

        return APIResponse.success({'roles': roles_info}, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@users_bp.route('/permissions', methods=['GET'])
@token_required
def get_permissions():
    try:
        return APIResponse.success({
            'resources': Role.get_all_resources(),
            'permissions': Role.get_all_permissions(),
            'role_permissions': ROLE_PERMISSIONS
        }, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)
