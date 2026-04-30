from functools import wraps
from datetime import datetime
from flask import request, jsonify
import jwt
from app.config import Config
from app.models.role import Role, Permission, Resource


def token_required(f):
    @wraps(f)
    def decorated(*args, **kwargs):
        token = request.headers.get('Authorization')
        if not token:
            return jsonify({'error': 'Token is missing'}), 401
        try:
            if token.startswith('Bearer '):
                token = token[7:]
            data = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            request.user = data
        except jwt.ExpiredSignatureError:
            return jsonify({'error': 'Token has expired'}), 401
        except jwt.InvalidTokenError:
            return jsonify({'error': 'Invalid token'}), 401
        return f(*args, **kwargs)
    return decorated


def role_required(*allowed_roles):
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated(*args, **kwargs):
            user_role = request.user.get('role', '')
            if user_role not in allowed_roles:
                return jsonify({'error': 'Insufficient permissions'}), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def permission_required(resource, permission):
    def decorator(f):
        @wraps(f)
        @token_required
        def decorated(*args, **kwargs):
            user_role = request.user.get('role', '')
            if not Role.has_permission(user_role, resource, permission):
                return jsonify({
                    'error': 'Permission denied',
                    'required': f'{resource}:{permission}'
                }), 403
            return f(*args, **kwargs)
        return decorated
    return decorator


def admin_required(f):
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        user_role = request.user.get('role', '')
        if user_role != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated


def validate_required(data, fields):
    missing = [f for f in fields if not data.get(f)]
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"
    return True, None


def validate_positive_number(value, field_name):
    try:
        num = float(value)
        if num < 0:
            return False, f"{field_name} must be positive"
        return True, num
    except (TypeError, ValueError):
        return False, f"{field_name} must be a valid number"


def validate_date_range(start_date, end_date):
    if start_date and end_date:
        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)
        if start_date > end_date:
            return False, "start_date must be before end_date"
    return True, None


def validate_object_id(id_str):
    """验证并转换字符串为 ObjectId"""
    try:
        from bson import ObjectId, InvalidId
        return ObjectId(id_str)
    except (InvalidId, TypeError, ValueError):
        return None
