# -*- coding: utf-8 -*-
"""
统一分页工具函数

提供标准化的分页查询功能，用于MongoDB集合的分页操作。

主要功能:
    - get_pagination_params: 从请求中获取分页参数
    - paginate_query: 执行分页查询
    - serialize_pagination_result: 序列化分页结果

使用示例:
    # 获取分页参数
    params = get_pagination_params(max_limit=100, default_limit=20)

    # 执行分页查询
    result = paginate_query(
        collection=db.users,
        query={'is_active': True},
        sort=[('created_at', -1)]
    )

    # 序列化结果
    response = serialize_pagination_result(
        items=result['items'],
        total=result['pagination']['total'],
        skip=result['pagination']['skip'],
        limit=result['pagination']['limit']
    )

作者: Liquor Supply Chain Team
创建日期: 2026-04-02
"""

from flask import request
from typing import Optional, List, Dict, Any, Tuple
from bson import ObjectId


def get_pagination_params(
    max_limit: int = 100,
    default_limit: int = 50,
    default_skip: int = 0
) -> Dict[str, int]:
    """
    从请求中获取分页参数

    从URL查询参数中提取 skip 和 limit，支持以下参数格式:
    - ?skip=0&limit=20
    - ?page=1&page_size=20  # 旧格式兼容

    Args:
        max_limit: 最大每页数量限制（防止查询过多数据）
        default_limit: 默认每页数量
        default_skip: 默认偏移量

    Returns:
        dict: 包含 skip 和 limit 的字典

    Raises:
        ValueError: 如果参数格式不正确

    示例:
        params = get_pagination_params(max_limit=100, default_limit=20)
        # 返回: {'skip': 0, 'limit': 20}
    """
    # 支持旧格式参数名
    page = request.args.get('page')
    page_size = request.args.get('page_size')

    # 如果使用旧格式，转换为新格式
    if page is not None and page_size is not None:
        try:
            page = int(page)
            page_size = int(page_size)
            skip = (page - 1) * page_size
            limit = min(page_size, max_limit)
            return {
                'skip': max(0, skip),
                'limit': max(1, limit)
            }
        except (ValueError, TypeError):
            pass

    # 新格式参数
    try:
        skip = int(request.args.get('skip', default_skip))
        limit = int(request.args.get('limit', default_limit))
    except (ValueError, TypeError):
        skip = default_skip
        limit = default_limit

    return {
        'skip': max(0, skip),
        'limit': min(max(1, limit), max_limit)
    }


def paginate_query(
    collection,
    query: Dict[str, Any],
    projection: Optional[Dict[str, Any]] = None,
    sort: Optional[List[Tuple[str, int]]] = None,
    max_limit: int = 100,
    default_limit: int = 50
) -> Dict[str, Any]:
    """
    执行分页查询

    对MongoDB集合执行分页查询，返回数据列表和分页信息。

    Args:
        collection: MongoDB集合对象
        query: 查询条件
        projection: 字段投影（指定返回的字段）
        sort: 排序条件，格式为 [('field', 1)] 或 [('field', -1)]
        max_limit: 最大每页数量限制
        default_limit: 默认每页数量

    Returns:
        dict: 包含 items 和 pagination 的字典
            - items: 查询到的数据列表
            - pagination: 分页信息
                - total: 总记录数
                - skip: 偏移量
                - limit: 每页数量
                - has_more: 是否还有更多数据

    示例:
        result = paginate_query(
            collection=db.users,
            query={'status': 'active'},
            projection={'name': 1, 'email': 1},
            sort=[('created_at', -1)]
        )
        # 返回: {
        #     'items': [...],
        #     'pagination': {
        #         'total': 100,
        #         'skip': 0,
        #         'limit': 20,
        #         'has_more': True
        #     }
        # }
    """
    params = get_pagination_params(max_limit, default_limit)

    # 构建查询游标
    cursor = collection.find(query, projection)

    # 应用排序
    if sort:
        cursor = cursor.sort(sort)

    # 获取总数（使用估算或精确计数）
    total = collection.count_documents(query)

    # 应用分页
    items = list(cursor.skip(params['skip']).limit(params['limit']))

    # 转换ObjectId为字符串
    items = [convert_objectid(item) for item in items]

    return {
        'items': items,
        'pagination': {
            'total': total,
            'skip': params['skip'],
            'limit': params['limit'],
            'has_more': params['skip'] + len(items) < total
        }
    }


def serialize_pagination_result(
    items: List[Any],
    total: int,
    skip: int,
    limit: int,
    message: str = '查询成功'
) -> Dict[str, Any]:
    """
    序列化分页结果

    将分页数据格式化为标准的API响应格式。

    Args:
        items: 数据列表
        total: 总记录数
        skip: 偏移量
        limit: 每页数量
        message: 成功消息

    Returns:
        dict: 标准化的分页响应格式

    示例:
        response = serialize_pagination_result(
            items=[...],
            total=100,
            skip=0,
            limit=20,
            message='查询成功'
        )
        # 返回: {
        #     'success': True,
        #     'message': '查询成功',
        #     'data': [...],
        #     'pagination': {
        #         'total': 100,
        #         'skip': 0,
        #         'limit': 20,
        #         'has_more': True
        #     }
        # }
    """
    return {
        'success': True,
        'message': message,
        'data': items,
        'pagination': {
            'total': total,
            'skip': skip,
            'limit': limit,
            'has_more': skip + len(items) < total
        }
    }


def paginate_aggregation(
    collection,
    pipeline: List[Dict[str, Any]],
    max_limit: int = 100,
    default_limit: int = 50
) -> Dict[str, Any]:
    """
    执行分页聚合查询

    对MongoDB集合执行带分页的聚合管道查询。

    Args:
        collection: MongoDB集合对象
        pipeline: 聚合管道
        max_limit: 最大每页数量限制
        default_limit: 默认每页数量

    Returns:
        dict: 包含 items 和 pagination 的字典

    注意:
        聚合管道中不应包含 $skip 和 $limit 阶段，
        此函数会自动添加。
    """
    params = get_pagination_params(max_limit, default_limit)

    # 构建聚合管道
    agg_pipeline = pipeline.copy()

    # 添加计数阶段（在主查询之前）
    count_pipeline = agg_pipeline + [{'$count': 'total'}]
    count_result = list(collection.aggregate(count_pipeline))
    total = count_result[0]['total'] if count_result else 0

    # 添加分页阶段
    agg_pipeline.append({'$skip': params['skip']})
    agg_pipeline.append({'$limit': params['limit']})

    # 执行聚合查询
    items = list(collection.aggregate(agg_pipeline))

    # 转换ObjectId为字符串
    items = [convert_objectid(item) for item in items]

    return {
        'items': items,
        'pagination': {
            'total': total,
            'skip': params['skip'],
            'limit': params['limit'],
            'has_more': params['skip'] + len(items) < total
        }
    }


def convert_objectid(doc: Dict[str, Any]) -> Dict[str, Any]:
    """
    递归转换文档中的ObjectId为字符串

    Args:
        doc: MongoDB文档

    Returns:
        转换后的文档

    示例:
        doc = {'_id': ObjectId('...'), 'name': 'test'}
        result = convert_objectid(doc)
        # 返回: {'_id': '...', 'name': 'test'}
    """
    if doc is None:
        return None

    if isinstance(doc, list):
        return [convert_objectid(item) for item in doc]

    if not isinstance(doc, dict):
        return doc

    result = {}
    for key, value in doc.items():
        if isinstance(value, ObjectId):
            result[key] = str(value)
        elif isinstance(value, dict):
            result[key] = convert_objectid(value)
        elif isinstance(value, list):
            result[key] = [convert_objectid(item) if isinstance(item, dict) else
                          str(item) if isinstance(item, ObjectId) else item
                          for item in value]
        else:
            result[key] = value

    return result


def calculate_pagination_metadata(
    total: int,
    skip: int,
    limit: int
) -> Dict[str, Any]:
    """
    计算分页元数据

    计算完整的分页信息，包括总页数、是否有上一页/下一页等。

    Args:
        total: 总记录数
        skip: 偏移量
        limit: 每页数量

    Returns:
        dict: 包含完整分页信息的字典

    示例:
        meta = calculate_pagination_metadata(total=100, skip=0, limit=20)
        # 返回: {
        #     'total': 100,
        #     'skip': 0,
        #     'limit': 20,
        #     'total_pages': 5,
        #     'current_page': 1,
        #     'has_next': True,
        #     'has_prev': False
        # }
    """
    total_pages = (total + limit - 1) // limit if limit > 0 else 0
    current_page = (skip // limit) + 1 if limit > 0 else 1

    return {
        'total': total,
        'skip': skip,
        'limit': limit,
        'total_pages': total_pages,
        'current_page': current_page,
        'has_next': current_page < total_pages,
        'has_prev': current_page > 1
    }
