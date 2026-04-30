from typing import Optional, Dict, List, Any, Union, Tuple, Callable
from bson import ObjectId
from bson.errors import InvalidId
from datetime import datetime
from functools import wraps
from flask import request, jsonify
import jwt
from app.config import Config

def serialize_doc(doc):
    """
    Serialize MongoDB document for JSON response.

    Converts ObjectId to string and datetime to ISO format strings.
    """
    if doc is None:
        return None
    if isinstance(doc, list):
        return [serialize_doc(d) for d in doc]
    if isinstance(doc, dict):
        result = {}
        for key, value in doc.items():
            if isinstance(value, ObjectId):
                result[key] = str(value)
            elif isinstance(value, datetime):
                result[key] = value.isoformat()
            elif isinstance(value, dict):
                result[key] = serialize_doc(value)
            elif isinstance(value, list):
                result[key] = [serialize_doc(v) if isinstance(v, dict) else str(v) if isinstance(v, ObjectId) else v for v in value]
            else:
                result[key] = value
        return result
    return doc

def validate_object_id(id_str: str) -> Optional[ObjectId]:
    """Validate and convert string to ObjectId."""
    try:
        return ObjectId(id_str)
    except (InvalidId, TypeError, ValueError):
        return None

def validate_required(data: Dict[str, Any], fields: List[str]) -> Tuple[bool, Optional[str]]:
    """Validate that required fields are present in data."""
    missing = [f for f in fields if not data.get(f)]
    if missing:
        return False, f"Missing required fields: {', '.join(missing)}"
    return True, None

def validate_positive_number(value: Any, field_name: str) -> Tuple[bool, Union[float, str]]:
    """Validate that value is a positive number."""
    try:
        num = float(value)
        if num < 0:
            return False, f"{field_name} must be positive"
        return True, num
    except (TypeError, ValueError):
        return False, f"{field_name} must be a valid number"

def validate_date_range(start_date: Any, end_date: Any) -> Tuple[bool, Optional[str]]:
    """Validate that start_date is before end_date."""
    if start_date and end_date:
        if isinstance(start_date, str):
            start_date = datetime.fromisoformat(start_date)
        if isinstance(end_date, str):
            end_date = datetime.fromisoformat(end_date)
        if start_date > end_date:
            return False, "start_date must be before end_date"
    return True, None

def token_required(f: Callable) -> Callable:
    """Decorator to require valid JWT token."""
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

def admin_required(f: Callable) -> Callable:
    """Decorator to require admin role."""
    @wraps(f)
    @token_required
    def decorated(*args, **kwargs):
        if request.user.get('role') != 'admin':
            return jsonify({'error': 'Admin access required'}), 403
        return f(*args, **kwargs)
    return decorated
