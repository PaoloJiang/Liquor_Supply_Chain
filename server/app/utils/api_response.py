"""
API响应和错误处理模块

提供统一的API响应格式和全局异常处理。

主要功能:
    - APIResponse: 统一API响应格式类
        * success: 成功响应
        * error: 错误响应
        * paginated: 分页响应（传统格式）
        * paginated_v2: 分页响应（新版格式）
        * created: 创建资源响应
        * updated: 更新成功响应
        * deleted: 删除成功响应
        * no_content: 无内容响应
        * accepted: 请求已接受响应

    - APIError及子类: 自定义异常类
        * ValidationError: 验证错误 (422)
        * NotFoundError: 资源不存在 (404)
        * UnauthorizedError: 未授权 (401)
        * ForbiddenError: 禁止访问 (403)
        * ConflictError: 资源冲突 (409)

    - register_error_handlers: 注册全局错误处理器
    - safe_api_handler: API处理器安全装饰器
    - add_security_headers: 添加安全响应头

使用示例:
    # 返回成功响应
    return APIResponse.success({'user': user})

    # 返回分页响应
    return APIResponse.paginated(items, total, page=1, page_size=20)

    # 返回错误响应
    return APIResponse.error('用户名已存在', code=409)

    # 抛出自定义异常
    raise NotFoundError('用户')

    # 使用装饰器
    @safe_api_handler
    def get_user():
        user = User.find(id)
        if not user:
            raise NotFoundError('用户')
        return APIResponse.success(user)

作者: Liquor Supply Chain Team
创建日期: 2026-04-02
"""
from flask import jsonify, request
from typing import Any, Optional, Dict, List, Union
from datetime import datetime
import traceback


class APIResponse:
    """
    统一API响应格式
    
    标准格式:
    {
        "success": true/false,
        "code": 200/400/404/500,
        "message": "操作成功",
        "data": {...},
        "errors": [{...}]  // 可选，验证错误
        "meta": {...}      // 可选，元数据
    }
    """
    
    @staticmethod
    def success(
        data: Any = None,
        message: str = "操作成功",
        code: int = 200,
        meta: Optional[Dict] = None
    ) -> tuple:
        """
        成功响应

        Args:
            data: 响应数据
            message: 成功消息
            code: HTTP状态码
            meta: 元数据（可选）

        Returns:
            (response, status_code)

        示例:
            APIResponse.success({'user': 'John'})
            APIResponse.success(data={'items': [...]}, meta={'total': 100})
        """
        response = {
            'success': True,
            'code': code,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }

        if data is not None:
            response['data'] = data

        if meta:
            response['meta'] = meta

        return jsonify(response), code
    
    @staticmethod
    def error(
        message: str,
        code: int = 400,
        errors: Optional[List[Dict]] = None,
        details: Optional[str] = None
    ) -> tuple:
        """
        错误响应
        
        Args:
            message: 错误消息
            code: HTTP状态码
            errors: 可选的验证错误列表
            details: 可选的详细错误信息（仅在调试模式显示）
        
        Returns:
            (response, status_code)
        """
        from flask import current_app
        
        response = {
            'success': False,
            'code': code,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        if errors:
            response['errors'] = errors
        
        if details and current_app.debug:
            response['details'] = details
        
        return jsonify(response), code
    
    @staticmethod
    def paginated(
        items: List[Any],
        total: int,
        page: int = 1,
        page_size: int = 20,
        message: str = "查询成功"
    ) -> tuple:
        """
        分页响应（传统格式）

        Args:
            items: 数据列表
            total: 总数
            page: 当前页
            page_size: 每页大小
            message: 成功消息

        Returns:
            (response, status_code)
        """
        total_pages = (total + page_size - 1) // page_size if page_size > 0 else 0

        response = {
            'success': True,
            'code': 200,
            'message': message,
            'timestamp': datetime.utcnow().isoformat(),
            'data': {
                'items': items,
                'pagination': {
                    'total': total,
                    'page': page,
                    'page_size': page_size,
                    'total_pages': total_pages,
                    'has_next': page < total_pages,
                    'has_prev': page > 1
                }
            }
        }

        return jsonify(response), 200

    @staticmethod
    def paginated_v2(
        items: List[Any],
        total: int,
        skip: int = 0,
        limit: int = 50,
        message: str = "查询成功"
    ) -> tuple:
        """
        分页响应（新版格式，使用skip/limit）

        与 paginated 方法相比，新版本使用 skip/limit 而不是 page/page_size，
        更适合 MongoDB 等数据库的分页查询。

        Args:
            items: 数据列表
            total: 总数
            skip: 偏移量
            limit: 每页大小
            message: 成功消息

        Returns:
            (response, status_code)

        示例:
            APIResponse.paginated_v2(
                items=[...],
                total=100,
                skip=0,
                limit=20
            )
        """
        response = {
            'success': True,
            'code': 200,
            'message': message,
            'timestamp': datetime.utcnow().isoformat(),
            'data': {
                'items': items,
                'pagination': {
                    'total': total,
                    'skip': skip,
                    'limit': limit,
                    'has_more': skip + len(items) < total
                }
            }
        }

        return jsonify(response), 200
    
    @staticmethod
    def created(
        data: Any = None,
        message: str = "创建成功",
        location: Optional[str] = None
    ) -> tuple:
        """
        资源创建响应
        
        Args:
            data: 创建的资源数据
            message: 成功消息
            location: 资源URL（可选）
        
        Returns:
            (response, status_code)
        """
        response = {
            'success': True,
            'code': 201,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }
        
        if data is not None:
            response['data'] = data
        
        resp = jsonify(response)
        
        if location:
            resp.headers['Location'] = location
        
        return resp, 201
    
    @staticmethod
    def no_content(message: str = "删除成功") -> tuple:
        """
        无内容响应（用于删除操作）

        Returns:
            (response, status_code)
        """
        return jsonify({
            'success': True,
            'code': 204,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }), 204

    @staticmethod
    def updated(
        data: Any = None,
        message: str = "更新成功",
        partial: bool = False
    ) -> tuple:
        """
        更新成功响应

        Args:
            data: 更新后的数据（可选）
            message: 成功消息
            partial: 是否为部分更新

        Returns:
            (response, status_code)

        示例:
            APIResponse.updated({'count': 1})
            APIResponse.updated(data={'id': 1, 'name': 'new'}, partial=True)
        """
        response = {
            'success': True,
            'code': 200,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }

        if data is not None:
            response['data'] = data

        if partial:
            response['partial'] = True

        return jsonify(response), 200

    @staticmethod
    def deleted(
        message: str = "删除成功",
        deleted_count: int = 1
    ) -> tuple:
        """
        删除成功响应

        Args:
            message: 成功消息
            deleted_count: 删除的数量

        Returns:
            (response, status_code)

        示例:
            APIResponse.deleted()
            APIResponse.deleted(deleted_count=5)
        """
        return jsonify({
            'success': True,
            'code': 200,
            'message': message,
            'timestamp': datetime.utcnow().isoformat(),
            'data': {
                'deleted_count': deleted_count
            }
        }), 200

    @staticmethod
    def accepted(
        data: Any = None,
        message: str = "请求已被接受",
        task_id: Optional[str] = None
    ) -> tuple:
        """
        请求已接受响应（用于异步操作）

        Args:
            data: 任务相关信息
            message: 成功消息
            task_id: 异步任务ID（可选）

        Returns:
            (response, status_code)

        示例:
            APIResponse.accepted(task_id='task-123')
        """
        response = {
            'success': True,
            'code': 202,
            'message': message,
            'timestamp': datetime.utcnow().isoformat()
        }

        if data is not None:
            response['data'] = data

        if task_id:
            response['task_id'] = task_id

        return jsonify(response), 202


class APIError(Exception):
    """
    自定义API异常
    
    支持的错误类型:
    - 400: 请求参数错误
    - 401: 未授权
    - 403: 禁止访问
    - 404: 资源不存在
    - 409: 资源冲突
    - 422: 验证错误
    - 500: 服务器错误
    """
    
    def __init__(
        self,
        message: str,
        code: int = 400,
        errors: Optional[List[Dict]] = None,
        details: Optional[str] = None
    ):
        super().__init__(message)
        self.message = message
        self.code = code
        self.errors = errors
        self.details = details
    
    def to_response(self) -> tuple:
        """转换为API响应"""
        return APIResponse.error(
            message=self.message,
            code=self.code,
            errors=self.errors,
            details=self.details
        )


class ValidationError(APIError):
    """验证错误"""
    
    def __init__(self, message: str = "验证失败", errors: Optional[List[Dict]] = None):
        super().__init__(
            message=message,
            code=422,
            errors=errors
        )


class NotFoundError(APIError):
    """资源不存在"""
    
    def __init__(self, resource: str = "资源"):
        super().__init__(
            message=f"{resource}不存在",
            code=404
        )


class UnauthorizedError(APIError):
    """未授权"""
    
    def __init__(self, message: str = "请先登录"):
        super().__init__(
            message=message,
            code=401
        )


class ForbiddenError(APIError):
    """禁止访问"""
    
    def __init__(self, message: str = "没有权限访问此资源"):
        super().__init__(
            message=message,
            code=403
        )


class ConflictError(APIError):
    """资源冲突"""
    
    def __init__(self, message: str = "资源已存在"):
        super().__init__(
            message=message,
            code=409
        )


def register_error_handlers(app):
    """
    注册全局错误处理器
    
    Args:
        app: Flask应用实例
    """
    from flask import current_app
    
    @app.errorhandler(400)
    def bad_request(error):
        return APIResponse.error(
            message="请求参数错误",
            code=400,
            details=str(error) if app.debug else None
        )
    
    @app.errorhandler(401)
    def unauthorized(error):
        return APIResponse.error(
            message="未授权访问",
            code=401
        )
    
    @app.errorhandler(403)
    def forbidden(error):
        return APIResponse.error(
            message="禁止访问",
            code=403
        )
    
    @app.errorhandler(404)
    def not_found(error):
        return APIResponse.error(
            message="请求的资源不存在",
            code=404
        )
    
    @app.errorhandler(405)
    def method_not_allowed(error):
        return APIResponse.error(
            message="不允许的请求方法",
            code=405
        )
    
    @app.errorhandler(409)
    def conflict(error):
        return APIResponse.error(
            message="资源冲突",
            code=409
        )
    
    @app.errorhandler(413)
    def request_entity_too_large(error):
        return APIResponse.error(
            message="请求实体过大",
            code=413
        )
    
    @app.errorhandler(422)
    def unprocessable_entity(error):
        return APIResponse.error(
            message="请求格式正确但无法处理",
            code=422
        )
    
    @app.errorhandler(429)
    def rate_limit_exceeded(error):
        return APIResponse.error(
            message="请求过于频繁，请稍后再试",
            code=429
        )
    
    @app.errorhandler(500)
    def internal_error(error):
        app.logger.error(f"内部服务器错误: {str(error)}")
        app.logger.error(traceback.format_exc())
        
        return APIResponse.error(
            message="服务器内部错误",
            code=500,
            details=str(error) if app.debug else None
        )
    
    @app.errorhandler(APIError)
    def handle_api_error(error):
        """处理自定义API异常"""
        return error.to_response()
    
    @app.errorhandler(Exception)
    def handle_exception(error):
        """处理未捕获的异常"""
        app.logger.exception("未处理的异常:")
        
        return APIResponse.error(
            message="发生未知错误",
            code=500,
            details=traceback.format_exc() if app.debug else None
        )


def safe_api_handler(func):
    """
    API处理器安全装饰器
    捕获异常并返回统一的错误响应
    
    Example:
        @app.route('/api/data')
        @safe_api_handler
        def get_data():
            data = expensive_operation()
            return APIResponse.success(data)
    """
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            return func(*args, **kwargs)
        except APIError as e:
            return e.to_response()
        except Exception as e:
            from flask import current_app
            current_app.logger.exception("API handler error:")
            return APIResponse.error(
                message="处理请求时发生错误",
                code=500,
                details=str(e) if current_app.debug else None
            )
    return wrapper


def add_security_headers(app):
    """
    添加安全响应头
    
    Args:
        app: Flask应用实例
    """
    @app.after_request
    def security_headers(response):
        response.headers['X-XSS-Protection'] = '1; mode=block'
        response.headers['X-Frame-Options'] = 'SAMEORIGIN'
        response.headers['X-Content-Type-Options'] = 'nosniff'
        response.headers['Referrer-Policy'] = 'strict-origin-when-cross-origin'
        
        if not app.debug:
            response.headers['Strict-Transport-Security'] = 'max-age=31536000; includeSubDomains'
        
        response.headers['X-Permitted-Cross-Domain-Policies'] = 'none'
        
        return response


from functools import wraps
