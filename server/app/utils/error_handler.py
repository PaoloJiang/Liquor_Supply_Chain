# -*- coding: utf-8 -*-
"""
统一错误处理工具

提供标准化的异常类和错误处理装饰器，用于统一管理API错误响应。

异常类:
    - APIError: 统一API异常基类
    - ValidationError: 验证错误
    - NotFoundError: 资源不存在
    - UnauthorizedError: 未授权
    - ForbiddenError: 禁止访问
    - ConflictError: 资源冲突

装饰器:
    - handle_api_errors: 统一错误处理装饰器

使用示例:
    @app.route('/api/users/<id>')
    @handle_api_errors
    def get_user(id):
        user = User.find_by_id(id)
        if not user:
            raise NotFoundError('用户')
        return user

作者: Liquor Supply Chain Team
创建日期: 2026-04-02
"""

from functools import wraps
from flask import jsonify, request
from typing import Optional, List, Dict, Any
import traceback


class APIError(Exception):
    """
    统一API异常基类

    所有自定义异常都应该继承此类。
    支持HTTP状态码、错误代码和详细信息的传递。

    属性:
        message: 错误消息
        code: 错误代码标识
        status_code: HTTP状态码
        details: 详细信息（可选）
    """

    def __init__(
        self,
        message: str,
        code: Optional[str] = None,
        status_code: int = 400,
        details: Optional[Any] = None
    ):
        """
        初始化API异常

        Args:
            message: 错误消息
            code: 错误代码（默认为 'API_ERROR'）
            status_code: HTTP状态码（默认为 400）
            details: 详细信息
        """
        super().__init__(message)
        self.message = message
        self.code = code or 'API_ERROR'
        self.status_code = status_code
        self.details = details

    def to_dict(self) -> Dict[str, Any]:
        """
        转换为字典格式

        Returns:
            包含错误信息的字典
        """
        result = {
            'success': False,
            'message': self.message,
            'code': self.code
        }
        if self.details:
            result['details'] = self.details
        return result

    def to_response(self) -> tuple:
        """
        转换为Flask响应

        Returns:
            (response, status_code)
        """
        return jsonify(self.to_dict()), self.status_code


class ValidationError(APIError):
    """
    验证错误

    用于请求参数验证失败的场景。
    HTTP状态码: 400
    错误代码: 'VALIDATION_ERROR'
    """

    def __init__(self, message: str = "验证失败", details: Optional[Any] = None):
        """
        初始化验证错误

        Args:
            message: 错误消息
            details: 详细的验证错误信息
        """
        super().__init__(message, 'VALIDATION_ERROR', 400, details)


class NotFoundError(APIError):
    """
    资源不存在错误

    用于查询不存在的资源。
    HTTP状态码: 404
    错误代码: 'NOT_FOUND'
    """

    def __init__(self, resource: str = "资源"):
        """
        初始化资源不存在错误

        Args:
            resource: 资源类型名称
        """
        super().__init__(f'{resource}不存在', 'NOT_FOUND', 404)


class UnauthorizedError(APIError):
    """
    未授权错误

    用于需要认证但未提供认证信息的场景。
    HTTP状态码: 401
    错误代码: 'UNAUTHORIZED'
    """

    def __init__(self, message: str = "请先登录"):
        """
        初始化未授权错误

        Args:
            message: 错误消息
        """
        super().__init__(message, 'UNAUTHORIZED', 401)


class ForbiddenError(APIError):
    """
    禁止访问错误

    用于已认证但没有权限访问资源的场景。
    HTTP状态码: 403
    错误代码: 'FORBIDDEN'
    """

    def __init__(self, message: str = "没有权限访问此资源"):
        """
        初始化禁止访问错误

        Args:
            message: 错误消息
        """
        super().__init__(message, 'FORBIDDEN', 403)


class ConflictError(APIError):
    """
    资源冲突错误

    用于创建重复资源或资源状态冲突的场景。
    HTTP状态码: 409
    错误代码: 'CONFLICT'
    """

    def __init__(self, message: str = "资源已存在"):
        """
        初始化资源冲突错误

        Args:
            message: 错误消息
        """
        super().__init__(message, 'CONFLICT', 409)


class ServiceUnavailableError(APIError):
    """
    服务不可用错误

    用于依赖服务不可用的场景。
    HTTP状态码: 503
    错误代码: 'SERVICE_UNAVAILABLE'
    """

    def __init__(self, message: str = "服务暂时不可用"):
        """
        初始化服务不可用错误

        Args:
            message: 错误消息
        """
        super().__init__(message, 'SERVICE_UNAVAILABLE', 503)


def handle_api_errors(f):
    """
    统一错误处理装饰器

    捕获函数中的异常并返回统一的错误响应格式。

    使用示例:
        @app.route('/api/users')
        @handle_api_errors
        def get_users():
            users = User.query.all()
            return jsonify({'users': users})

    Args:
        f: 要装饰的函数

    Returns:
        装饰后的函数
    """
    @wraps(f)
    def decorated(*args, **kwargs):
        """
        装饰器内部函数

        捕获并处理所有异常
        """
        try:
            return f(*args, **kwargs)
        except APIError as e:
            # 处理自定义API异常
            return e.to_response()
        except Exception as e:
            # 处理未知异常
            from flask import current_app

            # 记录错误日志
            current_app.logger.error(
                f"API错误 - 函数: {f.__name__}, "
                f"错误: {str(e)}, "
                f"路径: {request.path}, "
                f"方法: {request.method}"
            )
            current_app.logger.debug(traceback.format_exc())

            # 在调试模式下返回详细信息
            details = None
            if current_app.debug:
                details = str(e)

            return jsonify({
                'success': False,
                'message': '服务器内部错误',
                'code': 'INTERNAL_ERROR',
                'details': details
            }), 500

    return decorated


def safe_api_handler(f):
    """
    安全的API处理器装饰器

    与 handle_api_errors 功能相同，但提供更详细的错误信息。

    使用示例:
        @app.route('/api/data')
        @safe_api_handler
        def get_data():
            data = expensive_operation()
            return APIResponse.success(data)

    Args:
        f: 要装饰的函数

    Returns:
        装饰后的函数
    """
    @wraps(f)
    def wrapper(*args, **kwargs):
        """
        装饰器内部函数
        """
        try:
            return f(*args, **kwargs)
        except APIError as e:
            return e.to_response()
        except Exception as e:
            from flask import current_app
            current_app.logger.exception("API handler error:")
            return jsonify({
                'success': False,
                'message': '处理请求时发生错误',
                'code': 'INTERNAL_ERROR',
                'error': str(e) if current_app.debug else None
            }), 500

    return wrapper


def validate_required_params(*required_params):
    """
    验证必需参数的装饰器工厂

    使用示例:
        @app.route('/api/users', methods=['POST'])
        @validate_required_params('username', 'email', 'password')
        def create_user():
            # 这里可以安全地访问 request.json
            data = request.get_json()
            ...

    Args:
        *required_params: 必需的参数名

    Returns:
        装饰器函数
    """
    def decorator(f):
        @wraps(f)
        def decorated(*args, **kwargs):
            from flask import request

            data = request.get_json() or {}
            missing = [param for param in required_params if param not in data]

            if missing:
                raise ValidationError(
                    f"缺少必需参数: {', '.join(missing)}",
                    details={'missing_params': missing}
                )

            return f(*args, **kwargs)

        return decorated

    return decorator


def register_global_error_handlers(app):
    """
    注册全局错误处理器到Flask应用

    Args:
        app: Flask应用实例
    """
    @app.errorhandler(400)
    def bad_request(error):
        return jsonify({
            'success': False,
            'message': '请求参数错误',
            'code': 'BAD_REQUEST'
        }), 400

    @app.errorhandler(401)
    def unauthorized(error):
        return jsonify({
            'success': False,
            'message': '未授权访问',
            'code': 'UNAUTHORIZED'
        }), 401

    @app.errorhandler(403)
    def forbidden(error):
        return jsonify({
            'success': False,
            'message': '禁止访问',
            'code': 'FORBIDDEN'
        }), 403

    @app.errorhandler(404)
    def not_found(error):
        return jsonify({
            'success': False,
            'message': '请求的资源不存在',
            'code': 'NOT_FOUND'
        }), 404

    @app.errorhandler(405)
    def method_not_allowed(error):
        return jsonify({
            'success': False,
            'message': '不允许的请求方法',
            'code': 'METHOD_NOT_ALLOWED'
        }), 405

    @app.errorhandler(409)
    def conflict(error):
        return jsonify({
            'success': False,
            'message': '资源冲突',
            'code': 'CONFLICT'
        }), 409

    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        return jsonify({
            'success': False,
            'message': '请求过于频繁，请稍后再试',
            'code': 'RATE_LIMIT_EXCEEDED'
        }), 429

    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"内部服务器错误: {str(error)}")
        app.logger.error(traceback.format_exc())

        return jsonify({
            'success': False,
            'message': '服务器内部错误',
            'code': 'INTERNAL_ERROR'
        }), 500

    @app.errorhandler(APIError)
    def handle_api_error(error):
        """处理自定义API异常"""
        return error.to_response()

    @app.errorhandler(Exception)
    def handle_exception(error):
        """处理未捕获的异常"""
        app.logger.exception("未处理的异常:")

        return jsonify({
            'success': False,
            'message': '发生未知错误',
            'code': 'UNKNOWN_ERROR'
        }), 500
