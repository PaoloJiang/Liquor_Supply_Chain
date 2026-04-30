"""
API 文档生成器
提供自动化的 API 文档生成功能
"""
import inspect
from typing import Dict, List, Any, Optional
from datetime import datetime


class APIDocGenerator:
    """API 文档生成器"""

    def __init__(self):
        self.endpoints = []
        self.models = {}

    def register_endpoint(self, blueprint_name: str, rule: str, methods: List[str],
                         func, description: str = '', parameters: List[Dict] = None,
                         responses: Dict = None, tags: List[str] = None):
        """
        注册 API 端点

        Args:
            blueprint_name: Blueprint 名称
            rule: URL 规则
            methods: 支持的 HTTP 方法
            func: 处理函数
            description: 端点描述
            parameters: 参数列表
            responses: 响应定义
            tags: 标签列表
        """
        endpoint_doc = {
            'path': rule,
            'methods': methods,
            'blueprint': blueprint_name,
            'summary': description or func.__doc__.strip().split('\n')[0] if func.__doc__ else '',
            'description': description or (func.__doc__ or '').strip(),
            'parameters': parameters or [],
            'responses': responses or {},
            'tags': tags or [blueprint_name],
            'operation_id': f"{blueprint_name}_{rule.replace('/', '_')}"
        }

        self.endpoints.append(endpoint_doc)
        return endpoint_doc

    def register_model(self, name: str, properties: Dict[str, Dict],
                      description: str = ''):
        """
        注册数据模型

        Args:
            name: 模型名称
            properties: 属性定义
            description: 模型描述
        """
        self.models[name] = {
            'name': name,
            'description': description,
            'properties': properties
        }

    def generate_openapi_spec(self, title: str = 'Liquor Supply Chain API',
                             version: str = '2.2',
                             description: str = '酒类供应链管理系统API') -> Dict:
        """
        生成 OpenAPI 3.0 规范文档

        Returns:
            OpenAPI 规范字典
        """
        spec = {
            'openapi': '3.0.0',
            'info': {
                'title': title,
                'version': version,
                'description': description,
                'contact': {
                    'name': '技术支持',
                    'email': 'support@example.com'
                }
            },
            'servers': [
                {
                    'url': '/api',
                    'description': 'API 服务器'
                }
            ],
            'paths': {},
            'components': {
                'schemas': {},
                'securitySchemes': {
                    'BearerAuth': {
                        'type': 'http',
                        'scheme': 'bearer',
                        'bearerFormat': 'JWT'
                    }
                }
            },
            'tags': []
        }

        # 添加端点
        for endpoint in self.endpoints:
            path = endpoint['path']
            if path not in spec['paths']:
                spec['paths'][path] = {}

            for method in endpoint['methods']:
                method = method.lower()
                spec['paths'][path][method] = {
                    'summary': endpoint['summary'],
                    'description': endpoint['description'],
                    'operationId': endpoint['operation_id'],
                    'tags': endpoint['tags'],
                    'parameters': endpoint['parameters'],
                    'responses': endpoint['responses'] or {
                        '200': {'description': '成功'},
                        '400': {'description': '请求参数错误'},
                        '401': {'description': '未授权'},
                        '404': {'description': '资源不存在'},
                        '500': {'description': '服务器内部错误'}
                    }
                }

                # 添加安全要求
                if endpoint.get('requires_auth', True):
                    spec['paths'][path][method]['security'] = [{'BearerAuth': []}]

        # 添加模型
        for name, model in self.models.items():
            spec['components']['schemas'][name] = {
                'type': 'object',
                'description': model['description'],
                'properties': model['properties']
            }

        # 添加标签
        tags_set = set()
        for endpoint in self.endpoints:
            tags_set.update(endpoint['tags'])

        for tag in tags_set:
            spec['tags'].append({
                'name': tag,
                'description': f'{tag}相关的API端点'
            })

        return spec

    def generate_markdown(self) -> str:
        """
        生成 Markdown 格式的 API 文档

        Returns:
            Markdown 格式的文档字符串
        """
        lines = [
            f"# API 文档",
            f"",
            f"生成时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}",
            f"",
            f"## 目录",
            f""
        ]

        # 生成目录
        for endpoint in self.endpoints:
            for tag in endpoint['tags']:
                lines.append(f"- [{tag}](#{tag.lower().replace(' ', '-')})")

        lines.append("")

        # 按标签分组生成文档
        tags_dict = {}
        for endpoint in self.endpoints:
            for tag in endpoint['tags']:
                if tag not in tags_dict:
                    tags_dict[tag] = []
                tags_dict[tag].append(endpoint)

        for tag, endpoints in tags_dict.items():
            lines.append(f"## {tag}")
            lines.append("")

            for endpoint in endpoints:
                lines.append(f"### {endpoint['path']}")
                lines.append("")
                lines.append(f"**方法**: `{' | '.join(endpoint['methods'])}`")
                lines.append("")
                lines.append(f"**描述**: {endpoint['summary']}")
                lines.append("")

                if endpoint['parameters']:
                    lines.append("**参数**:")
                    lines.append("")
                    lines.append("| 名称 | 类型 | 必填 | 描述 |")
                    lines.append("|------|------|------|------|")
                    for param in endpoint['parameters']:
                        required = '是' if param.get('required') else '否'
                        lines.append(f"| {param.get('name')} | {param.get('type')} | {required} | {param.get('description')} |")
                    lines.append("")

                if endpoint['responses']:
                    lines.append("**响应**:")
                    lines.append("")
                    for code, resp in endpoint['responses'].items():
                        lines.append(f"- `{code}`: {resp.get('description', '')}")
                    lines.append("")

                lines.append("---")
                lines.append("")

        return '\n'.join(lines)


# 全局文档生成器实例
api_doc = APIDocGenerator()


def document_blueprint(blueprint, endpoints_config: Dict):
    """
    装饰器：为 Blueprint 注册 API 文档

    Args:
        blueprint: Flask Blueprint
        endpoints_config: 端点配置字典
    """
    def decorator(func):
        def wrapper(*args, **kwargs):
            return func(*args, **kwargs)
        wrapper._api_doc = endpoints_config
        return wrapper
    return decorator


def register_api_doc(blueprint_name: str, rule: str, methods: List[str],
                    description: str = '', parameters: List[Dict] = None,
                    responses: Dict = None, tags: List[str] = None):
    """
    装饰器：注册 API 端点文档

    Usage:
        @register_api_doc('users', '/users', ['GET'],
                         description='获取用户列表',
                         parameters=[
                             {'name': 'page', 'type': 'integer', 'description': '页码'}
                         ])
        def get_users():
            pass
    """
    def decorator(func):
        api_doc.register_endpoint(
            blueprint_name=blueprint_name,
            rule=rule,
            methods=methods,
            func=func,
            description=description,
            parameters=parameters,
            responses=responses,
            tags=tags
        )
        return func
    return decorator
