"""
API Response 和 Error Handler 测试

测试 api_response.py 中的所有类和函数
"""
import os
import sys
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime

# Set test environment
os.environ['TESTING'] = 'true'
os.environ['SECRET_KEY'] = 'test-secret-key-for-testing-only'
os.environ['DEBUG'] = 'true'

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


class TestAPIResponseSuccess:
    """测试 APIResponse.success 方法"""

    def test_success_with_data(self, app):
        """测试带数据的成功响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.success(
                data={'user': 'test_user'},
                message='登录成功'
            )
            
            json_data = response.get_json()
            assert status_code == 200
            assert json_data['success'] is True
            assert json_data['code'] == 200
            assert json_data['message'] == '登录成功'
            assert json_data['data'] == {'user': 'test_user'}
            assert 'timestamp' in json_data

    def test_success_without_data(self, app):
        """测试不带数据的成功响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.success(message='操作完成')
            
            json_data = response.get_json()
            assert status_code == 200
            assert json_data['success'] is True
            assert 'data' not in json_data

    def test_success_with_custom_code(self, app):
        """测试自定义状态码"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.success(
                data={'id': 1},
                code=201
            )
            
            assert status_code == 201
            json_data = response.get_json()
            assert json_data['code'] == 201

    def test_success_with_meta(self, app):
        """测试带元数据的成功响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.success(
                data=[1, 2, 3],
                meta={'total': 100, 'page': 1}
            )
            
            json_data = response.get_json()
            assert json_data['meta'] == {'total': 100, 'page': 1}

    def test_success_default_message(self, app):
        """测试默认消息"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.success()
            
            json_data = response.get_json()
            assert json_data['message'] == '操作成功'


class TestAPIResponseError:
    """测试 APIResponse.error 方法"""

    def test_error_basic(self, app):
        """测试基本错误响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.error(
                message='参数错误',
                code=400
            )
            
            json_data = response.get_json()
            assert json_data['success'] is False
            assert json_data['code'] == 400
            assert json_data['message'] == '参数错误'
            assert 'timestamp' in json_data

    def test_error_with_errors_list(self, app):
        """测试带验证错误列表"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            errors = [
                {'field': 'username', 'message': '用户名不能为空'},
                {'field': 'password', 'message': '密码至少6位'}
            ]
            
            response, status_code = APIResponse.error(
                message='验证失败',
                code=422,
                errors=errors
            )
            
            json_data = response.get_json()
            assert json_data['errors'] == errors

    def test_error_with_details_debug(self, app):
        """测试调试模式下的详细错误"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.error(
                message='服务器错误',
                code=500,
                details='Traceback: ...'
            )
            
            json_data = response.get_json()
            assert 'details' in json_data
            assert json_data['details'] == 'Traceback: ...'


class TestAPIResponsePaginated:
    """测试 APIResponse.paginated 方法"""

    def test_paginated_basic(self, app):
        """测试基本分页响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            items = [{'id': 1}, {'id': 2}]
            response, status_code = APIResponse.paginated(
                items=items,
                total=100,
                page=1,
                page_size=20
            )
            
            json_data = response.get_json()
            assert json_data['success'] is True
            assert json_data['data']['items'] == items
            assert json_data['data']['pagination']['total'] == 100
            assert json_data['data']['pagination']['page'] == 1
            assert json_data['data']['pagination']['page_size'] == 20
            assert json_data['data']['pagination']['total_pages'] == 5

    def test_paginated_has_next(self, app):
        """测试有下一页"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.paginated(
                items=[1, 2],
                total=100,
                page=1,
                page_size=20
            )
            
            pagination = response.get_json()['data']['pagination']
            assert pagination['has_next'] is True
            assert pagination['has_prev'] is False

    def test_paginated_has_prev(self, app):
        """测试有上一页"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.paginated(
                items=[1, 2],
                total=100,
                page=3,
                page_size=20
            )
            
            pagination = response.get_json()['data']['pagination']
            assert pagination['has_next'] is True
            assert pagination['has_prev'] is True

    def test_paginated_last_page(self, app):
        """测试最后一页"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.paginated(
                items=[1],
                total=100,
                page=5,
                page_size=20
            )
            
            pagination = response.get_json()['data']['pagination']
            assert pagination['has_next'] is False
            assert pagination['has_prev'] is True

    def test_paginated_zero_page_size(self, app):
        """测试零页大小"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.paginated(
                items=[],
                total=100,
                page=1,
                page_size=0
            )
            
            pagination = response.get_json()['data']['pagination']
            assert pagination['total_pages'] == 0

    def test_paginated_empty_items(self, app):
        """测试空数据"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.paginated(
                items=[],
                total=0,
                page=1,
                page_size=20
            )
            
            json_data = response.get_json()
            assert json_data['data']['items'] == []


class TestAPIResponsePaginatedV2:
    """测试 APIResponse.paginated_v2 方法 (新版skip/limit格式)"""

    def test_paginated_v2_basic(self, app):
        """测试基本分页响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            items = [{'id': 1}, {'id': 2}]
            response, status_code = APIResponse.paginated_v2(
                items=items,
                total=100,
                skip=0,
                limit=20
            )
            
            json_data = response.get_json()
            assert json_data['success'] is True
            assert json_data['data']['items'] == items
            assert json_data['data']['pagination']['total'] == 100
            assert json_data['data']['pagination']['skip'] == 0
            assert json_data['data']['pagination']['limit'] == 20

    def test_paginated_v2_has_more(self, app):
        """测试有更多数据"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.paginated_v2(
                items=[1, 2, 3],
                total=100,
                skip=0,
                limit=20
            )
            
            pagination = response.get_json()['data']['pagination']
            assert pagination['has_more'] is True

    def test_paginated_v2_no_more(self, app):
        """测试没有更多数据"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.paginated_v2(
                items=[1, 2],
                total=22,
                skip=20,
                limit=20
            )
            
            pagination = response.get_json()['data']['pagination']
            assert pagination['has_more'] is False


class TestAPIResponseCreated:
    """测试 APIResponse.created 方法"""

    def test_created_basic(self, app):
        """测试基本创建响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.created(
                data={'id': 1, 'name': 'test'}
            )
            
            assert status_code == 201
            json_data = response.get_json()
            assert json_data['success'] is True
            assert json_data['code'] == 201
            assert json_data['data'] == {'id': 1, 'name': 'test'}

    def test_created_with_location(self, app):
        """测试带Location头的创建响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.created(
                data={'id': 1},
                location='/api/users/1'
            )
            
            assert status_code == 201
            assert response.headers.get('Location') == '/api/users/1'

    def test_created_without_data(self, app):
        """测试不带数据的创建响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.created()
            
            json_data = response.get_json()
            assert 'data' not in json_data


class TestAPIResponseNoContent:
    """测试 APIResponse.no_content 方法"""

    def test_no_content_basic(self, app):
        """测试基本无内容响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.no_content()
            
            assert status_code == 204
            json_data = response.get_json()
            assert json_data['success'] is True
            assert json_data['code'] == 204
            assert json_data['message'] == '删除成功'

    def test_no_content_custom_message(self, app):
        """测试自定义消息"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.no_content(message='操作完成')
            
            json_data = response.get_json()
            assert json_data['message'] == '操作完成'


class TestAPIResponseUpdated:
    """测试 APIResponse.updated 方法"""

    def test_updated_basic(self, app):
        """测试基本更新响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.updated(data={'count': 1})
            
            json_data = response.get_json()
            assert json_data['success'] is True
            assert json_data['code'] == 200
            assert json_data['data'] == {'count': 1}

    def test_updated_partial(self, app):
        """测试部分更新"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.updated(
                data={'name': 'new'},
                partial=True
            )
            
            json_data = response.get_json()
            assert json_data['partial'] is True

    def test_updated_full(self, app):
        """测试完整更新"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.updated(partial=False)
            
            json_data = response.get_json()
            assert 'partial' not in json_data or json_data.get('partial') is False


class TestAPIResponseDeleted:
    """测试 APIResponse.deleted 方法"""

    def test_deleted_basic(self, app):
        """测试基本删除响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.deleted()
            
            json_data = response.get_json()
            assert json_data['success'] is True
            assert json_data['code'] == 200
            assert json_data['data']['deleted_count'] == 1

    def test_deleted_custom_count(self, app):
        """测试自定义删除数量"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.deleted(deleted_count=5)
            
            json_data = response.get_json()
            assert json_data['data']['deleted_count'] == 5


class TestAPIResponseAccepted:
    """测试 APIResponse.accepted 方法"""

    def test_accepted_basic(self, app):
        """测试基本接受响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.accepted()
            
            assert status_code == 202
            json_data = response.get_json()
            assert json_data['success'] is True
            assert json_data['code'] == 202

    def test_accepted_with_task_id(self, app):
        """测试带任务ID的响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.accepted(task_id='task-123')
            
            json_data = response.get_json()
            assert json_data['task_id'] == 'task-123'

    def test_accepted_with_data(self, app):
        """测试带数据的响应"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, status_code = APIResponse.accepted(
                data={'status': 'processing'}
            )
            
            json_data = response.get_json()
            assert json_data['data'] == {'status': 'processing'}


class TestAPIError:
    """测试 APIError 及子类"""

    def test_api_error_basic(self, app):
        """测试基本API错误"""
        with app.app_context():
            from app.utils.api_response import APIError
            
            error = APIError('服务器错误', code=500)
            assert error.message == '服务器错误'
            assert error.code == 500
            
            response, status_code = error.to_response()
            json_data = response.get_json()
            assert json_data['success'] is False
            assert json_data['code'] == 500
            assert json_data['message'] == '服务器错误'

    def test_api_error_with_errors(self, app):
        """测试带验证错误的API错误"""
        with app.app_context():
            from app.utils.api_response import APIError
            
            errors = [{'field': 'name', 'message': '必填'}]
            error = APIError('验证失败', code=422, errors=errors)
            
            response, status_code = error.to_response()
            json_data = response.get_json()
            assert json_data['errors'] == errors


class TestValidationError:
    """测试 ValidationError"""

    def test_validation_error_default(self, app):
        """测试默认验证错误"""
        with app.app_context():
            from app.utils.api_response import ValidationError
            
            error = ValidationError()
            assert error.code == 422
            assert error.message == '验证失败'
            
            response, status_code = error.to_response()
            assert status_code == 422

    def test_validation_error_custom_message(self, app):
        """测试自定义消息的验证错误"""
        with app.app_context():
            from app.utils.api_response import ValidationError
            
            error = ValidationError('字段验证失败')
            assert error.message == '字段验证失败'

    def test_validation_error_with_errors_list(self, app):
        """测试带错误列表的验证错误"""
        with app.app_context():
            from app.utils.api_response import ValidationError
            
            errors = [{'field': 'email', 'message': '格式错误'}]
            error = ValidationError(errors=errors)
            assert error.errors == errors


class TestNotFoundError:
    """测试 NotFoundError"""

    def test_not_found_error_default(self, app):
        """测试默认资源不存在错误"""
        with app.app_context():
            from app.utils.api_response import NotFoundError
            
            error = NotFoundError()
            assert error.code == 404
            assert error.message == '资源不存在'

    def test_not_found_error_custom_resource(self, app):
        """测试自定义资源类型"""
        with app.app_context():
            from app.utils.api_response import NotFoundError
            
            error = NotFoundError('用户')
            assert error.message == '用户不存在'


class TestUnauthorizedError:
    """测试 UnauthorizedError"""

    def test_unauthorized_error_default(self, app):
        """测试默认未授权错误"""
        with app.app_context():
            from app.utils.api_response import UnauthorizedError
            
            error = UnauthorizedError()
            assert error.code == 401
            assert error.message == '请先登录'

    def test_unauthorized_error_custom_message(self, app):
        """测试自定义未授权消息"""
        with app.app_context():
            from app.utils.api_response import UnauthorizedError
            
            error = UnauthorizedError('Token已过期')
            assert error.message == 'Token已过期'


class TestForbiddenError:
    """测试 ForbiddenError"""

    def test_forbidden_error_default(self, app):
        """测试默认禁止访问错误"""
        with app.app_context():
            from app.utils.api_response import ForbiddenError
            
            error = ForbiddenError()
            assert error.code == 403
            assert error.message == '没有权限访问此资源'

    def test_forbidden_error_custom_message(self, app):
        """测试自定义禁止访问消息"""
        with app.app_context():
            from app.utils.api_response import ForbiddenError
            
            error = ForbiddenError('管理员才能访问')
            assert error.message == '管理员才能访问'


class TestConflictError:
    """测试 ConflictError"""

    def test_conflict_error_default(self, app):
        """测试默认资源冲突错误"""
        with app.app_context():
            from app.utils.api_response import ConflictError
            
            error = ConflictError()
            assert error.code == 409
            assert error.message == '资源已存在'

    def test_conflict_error_custom_message(self, app):
        """测试自定义资源冲突消息"""
        with app.app_context():
            from app.utils.api_response import ConflictError
            
            error = ConflictError('用户名已被注册')
            assert error.message == '用户名已被注册'


class TestRegisterErrorHandlers:
    """测试 register_error_handlers 函数"""

    def test_register_error_handlers(self, app):
        """测试错误处理器注册"""
        from app.utils.api_response import register_error_handlers
        
        # Should not raise exception
        register_error_handlers(app)

    def test_handler_404(self, app):
        """测试404错误处理"""
        from app.utils.api_response import register_error_handlers
        
        register_error_handlers(app)
        response = app.test_client().get('/nonexistent-endpoint-12345')
        
        json_data = response.get_json()
        assert json_data['success'] is False
        assert json_data['code'] == 404

    def test_handler_400(self):
        """测试400错误处理 - 使用独立Flask实例"""
        from flask import Flask
        from app.utils.api_response import register_error_handlers, APIResponse
        
        # 创建独立的测试Flask应用
        test_app = Flask(__name__)
        test_app.config['TESTING'] = True
        test_app.config['DEBUG'] = True
        register_error_handlers(test_app)
        
        # Simulate 400 error
        @test_app.route('/test-400')
        def test_400():
            from werkzeug.exceptions import BadRequest
            raise BadRequest('Invalid parameter')
        
        client = test_app.test_client()
        response = client.get('/test-400')
        json_data = response.get_json()
        assert json_data['success'] is False
        assert json_data['code'] == 400


class TestSafeApiHandler:
    """测试 safe_api_handler 装饰器"""

    def test_safe_handler_success(self, app):
        """测试安全处理器成功场景"""
        from app.utils.api_response import safe_api_handler, APIResponse
        
        @safe_api_handler
        def success_handler():
            return APIResponse.success({'data': 'test'})
        
        with app.app_context():
            response, status_code = success_handler()
            json_data = response.get_json()
            assert json_data['success'] is True

    def test_safe_handler_api_error(self, app):
        """测试安全处理器捕获API错误"""
        from app.utils.api_response import safe_api_handler, NotFoundError, APIResponse
        
        @safe_api_handler
        def not_found_handler():
            raise NotFoundError('用户')
        
        with app.app_context():
            response, status_code = not_found_handler()
            json_data = response.get_json()
            assert json_data['success'] is False
            assert json_data['code'] == 404

    def test_safe_handler_generic_exception(self, app):
        """测试安全处理器捕获通用异常"""
        from app.utils.api_response import safe_api_handler
        
        @safe_api_handler
        def error_handler():
            raise ValueError('测试错误')
        
        with app.app_context():
            response, status_code = error_handler()
            json_data = response.get_json()
            assert json_data['success'] is False
            assert json_data['code'] == 500


class TestAddSecurityHeaders:
    """测试 add_security_headers 函数"""

    def test_add_security_headers(self):
        """测试安全响应头添加 - 使用独立Flask实例"""
        from flask import Flask
        from app.utils.api_response import add_security_headers
        
        # 创建独立的测试Flask应用
        test_app = Flask(__name__)
        test_app.config['TESTING'] = True
        test_app.config['DEBUG'] = True
        add_security_headers(test_app)
        
        with test_app.test_client() as client:
            response = client.get('/')
            
            assert response.headers.get('X-XSS-Protection') == '1; mode=block'
            assert response.headers.get('X-Frame-Options') == 'SAMEORIGIN'
            assert response.headers.get('X-Content-Type-Options') == 'nosniff'
            assert response.headers.get('X-Permitted-Cross-Domain-Policies') == 'none'


class TestTimestampFormat:
    """测试时间戳格式"""

    def test_timestamp_is_iso_format(self, app):
        """测试时间戳是ISO格式"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            import re
            
            response, _ = APIResponse.success()
            json_data = response.get_json()
            
            # ISO format: YYYY-MM-DDTHH:MM:SS
            iso_pattern = r'\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}'
            assert re.match(iso_pattern, json_data['timestamp'])


class TestEdgeCases:
    """边界情况测试"""

    def test_error_with_none_details(self, app):
        """测试details为None时不包含details字段"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, _ = APIResponse.error(
                message='错误',
                code=400,
                details=None
            )
            
            json_data = response.get_json()
            assert 'details' not in json_data

    def test_success_with_none_data(self, app):
        """测试data为None时不包含data字段"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, _ = APIResponse.success(data=None)
            
            json_data = response.get_json()
            assert 'data' not in json_data

    def test_pagination_zero_total(self, app):
        """测试总数为0的分页"""
        with app.app_context():
            from app.utils.api_response import APIResponse
            
            response, _ = APIResponse.paginated(
                items=[],
                total=0,
                page=1,
                page_size=20
            )
            
            json_data = response.get_json()
            assert json_data['data']['pagination']['total'] == 0
            assert json_data['data']['pagination']['total_pages'] == 0