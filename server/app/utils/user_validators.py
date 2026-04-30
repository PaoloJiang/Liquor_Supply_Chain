from flask import Blueprint, request, jsonify
from app.models.user import User
from app.models.role import Role, Permission, Resource
from app.utils.rbac import token_required, admin_required, permission_required
from app.utils.validators import serialize_doc, validate_object_id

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

        return jsonify({
            'users': safe_users,
            'total': total,
            'skip': skip,
            'limit': limit
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/<user_id>', methods=['GET'])
@token_required
@permission_required(Resource.USERS, Permission.VIEW)
def get_user(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return jsonify({'error': 'Invalid user ID'}), 400

        user = User.find_by_id(object_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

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

        return jsonify(safe_user), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/', methods=['POST'])
@admin_required
def create_user():
    try:
        data = request.get_json()

        required_fields = ['username', 'password']
        for field in required_fields:
            if not data.get(field):
                return jsonify({'error': f'{field} is required'}), 400

        if data.get('role') and data['role'] not in Role.ROLES:
            return jsonify({'error': f'Invalid role. Must be one of: {", ".join(Role.ROLES)}'}), 400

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

        return jsonify({'message': 'User created successfully', 'user': user}), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/<user_id>', methods=['PUT'])
@admin_required
def update_user(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return jsonify({'error': 'Invalid user ID'}), 400

        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        if data.get('role') and data['role'] not in Role.ROLES:
            return jsonify({'error': f'Invalid role. Must be one of: {", ".join(Role.ROLES)}'}), 400

        if '_id' in data:
            del data['_id']
        if 'password_hash' in data:
            del data['password_hash']

        user = User.update(object_id, data)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        return jsonify({'message': 'User updated successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/<user_id>', methods=['DELETE'])
@admin_required
def delete_user(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return jsonify({'error': 'Invalid user ID'}), 400

        user = User.find_by_id(object_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        if user.get('role') == 'admin':
            return jsonify({'error': 'Cannot delete admin user'}), 400

        User.delete(object_id)
        return jsonify({'message': 'User deleted successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/<user_id>/reset-password', methods=['POST'])
@admin_required
def reset_password(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return jsonify({'error': 'Invalid user ID'}), 400

        data = request.get_json()
        new_password = data.get('new_password')
        if not new_password or len(new_password) < 6:
            return jsonify({'error': 'Password must be at least 6 characters'}), 400

        user = User.find_by_id(object_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        User.reset_password(object_id, new_password)
        return jsonify({'message': 'Password reset successfully'}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/<user_id>/toggle-status', methods=['POST'])
@admin_required
def toggle_user_status(user_id):
    try:
        object_id = validate_object_id(user_id)
        if not object_id:
            return jsonify({'error': 'Invalid user ID'}), 400

        user = User.find_by_id(object_id)
        if not user:
            return jsonify({'error': 'User not found'}), 404

        if user.get('role') == 'admin':
            return jsonify({'error': 'Cannot disable admin user'}), 400

        new_status = not user.get('is_active', True)
        User.update(object_id, {'is_active': new_status})
        return jsonify({
            'message': f'User {"enabled" if new_status else "disabled"} successfully',
            'is_active': new_status
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/<user_id>/login-history', methods=['GET'])
@token_required
def get_login_history(user_id):
    try:
        current_user_id = request.user.get('user_id')
        user_role = request.user.get('role')

        if user_id != current_user_id and user_role != 'admin':
            return jsonify({'error': 'Access denied'}), 403

        object_id = validate_object_id(user_id)
        if not object_id:
            return jsonify({'error': 'Invalid user ID'}), 400

        limit = min(int(request.args.get('limit', 20)), 50)
        history = User.get_login_history(object_id, limit=limit)

        return jsonify({'history': history}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/roles', methods=['GET'])
@token_required
def get_roles():
    try:
        roles_info = []
        for role_name in Role.ROLES:
            roles_info.append({
                'name': role_name,
                'description': Role.ROLES.get(role_name, {}).get('description', ''),
                'permissions': Role.ROLES.get(role_name, {}).get('permissions', {})
            })

        return jsonify({'roles': roles_info}), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500


@users_bp.route('/permissions', methods=['GET'])
@token_required
def get_permissions():
    try:
        return jsonify({
            'resources': Role.get_all_resources(),
            'permissions': Role.get_all_permissions(),
            'role_permissions': Role.ROLES
        }), 200
    except Exception as e:
        return jsonify({'error': str(e)}), 500
