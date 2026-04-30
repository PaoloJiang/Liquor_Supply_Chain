"""
API 文档模块
提供自动化的 API 文档生成功能
"""
from .api_docs import (
    APIDocGenerator,
    api_doc,
    document_blueprint,
    register_api_doc
)

__all__ = [
    'APIDocGenerator',
    'api_doc',
    'document_blueprint',
    'register_api_doc'
]
