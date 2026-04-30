"""
数据库查询优化工具
提供高效的查询模式和最佳实践

@module query_optimizer
@version 1.0.0
"""

from typing import List, Dict, Optional, Any
from pymongo import ASCENDING, DESCENDING


class QueryBuilder:
    """
    查询构建器
    提供链式调用风格的数据库查询
    """

    def __init__(self, collection):
        """
        初始化查询构建器

        Args:
            collection: MongoDB集合对象
        """
        self.collection = collection
        self.query = {}
        self.projection = None
        self.sort_fields = []
        self.skip_value = 0
        self.limit_value = None

    def filter(self, **kwargs):
        """
        添加过滤条件

        Args:
            **kwargs: 字段名和值的键值对

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        self.query.update(kwargs)
        return self

    def in_filter(self, field: str, values: List):
        """
        添加 IN 查询

        Args:
            field: 字段名
            values: 值列表

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        if values:
            self.query[field] = {'$in': values}
        return self

    def not_in_filter(self, field: str, values: List):
        """
        添加 NOT IN 查询

        Args:
            field: 字段名
            values: 值列表

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        if values:
            self.query[field] = {'$nin': values}
        return self

    def range_filter(self, field: str, min_val=None, max_val=None):
        """
        添加范围查询

        Args:
            field: 字段名
            min_val: 最小值
            max_val: 最大值

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        range_query = {}
        if min_val is not None:
            range_query['$gte'] = min_val
        if max_val is not None:
            range_query['$lte'] = max_val
        if range_query:
            self.query[field] = range_query
        return self

    def text_search(self, field: str, keyword: str):
        """
        添加文本搜索（正则表达式）

        Args:
            field: 字段名
            keyword: 搜索关键词

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        if keyword:
            self.query[field] = {'$regex': keyword, '$options': 'i'}
        return self

    def exists(self, field: str, exists: bool = True):
        """
        添加存在性查询

        Args:
            field: 字段名
            exists: 是否存在

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        self.query[field] = {'$exists': exists}
        return self

    def select(self, *fields: str):
        """
        选择返回字段

        Args:
            *fields: 要返回的字段名

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        projection = {'_id': 1}
        for field in fields:
            projection[field] = 1
        self.projection = projection
        return self

    def exclude(self, *fields: str):
        """
        排除返回字段

        Args:
            *fields: 要排除的字段名

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        projection = {'_id': 1}
        for field in fields:
            projection[field] = 0
        self.projection = projection
        return self

    def order_by(self, field: str, direction: str = 'asc'):
        """
        添加排序

        Args:
            field: 排序字段
            direction: 排序方向，'asc' 或 'desc'

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        direction = ASCENDING if direction == 'asc' else DESCENDING
        self.sort_fields.append((field, direction))
        return self

    def paginate(self, page: int = 1, page_size: int = 20):
        """
        添加分页

        Args:
            page: 页码（从1开始）
            page_size: 每页数量

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        self.skip_value = (page - 1) * page_size
        self.limit_value = page_size
        return self

    def limit_results(self, limit: int):
        """
        限制结果数量

        Args:
            limit: 限制数量

        Returns:
            QueryBuilder: 返回self以支持链式调用
        """
        self.limit_value = limit
        return self

    def execute(self) -> List[Dict]:
        """
        执行查询

        Returns:
            List[Dict]: 查询结果列表
        """
        cursor = self.collection.find(self.query, self.projection)

        if self.sort_fields:
            cursor = cursor.sort(self.sort_fields)

        if self.skip_value:
            cursor = cursor.skip(self.skip_value)

        if self.limit_value:
            cursor = cursor.limit(self.limit_value)

        return list(cursor)

    def count(self) -> int:
        """
        获取总数

        Returns:
            int: 符合条件的文档数量
        """
        return self.collection.count_documents(self.query)


class AggregationBuilder:
    """
    聚合查询构建器
    提供链式调用风格的聚合查询
    """

    def __init__(self, collection):
        """
        初始化聚合查询构建器

        Args:
            collection: MongoDB集合对象
        """
        self.collection = collection
        self.pipeline = []

    def match(self, condition: Dict):
        """
        $match 阶段

        Args:
            condition: 匹配条件

        Returns:
            AggregationBuilder: 返回self以支持链式调用
        """
        self.pipeline.append({'$match': condition})
        return self

    def group(self, group_id: str, fields: Dict):
        """
        $group 阶段

        Args:
            group_id: 分组字段
            fields: 聚合字段

        Returns:
            AggregationBuilder: 返回self以支持链式调用
        """
        group_stage = {'$group': {'_id': f'${group_id}'}}
        group_stage['$group'].update(fields)
        self.pipeline.append(group_stage)
        return self

    def sort_by_count(self, order: str = 'desc'):
        """
        按计数排序

        Args:
            order: 排序方向，'desc' 或 'asc'

        Returns:
            AggregationBuilder: 返回self以支持链式调用
        """
        direction = DESCENDING if order == 'desc' else ASCENDING
        self.pipeline.append({'$sort': {'count': direction}})
        return self

    def limit(self, limit: int):
        """
        限制结果数量

        Args:
            limit: 限制数量

        Returns:
            AggregationBuilder: 返回self以支持链式调用
        """
        self.pipeline.append({'$limit': limit})
        return self

    def project(self, fields: Dict):
        """
        $project 阶段

        Args:
            fields: 投影字段

        Returns:
            AggregationBuilder: 返回self以支持链式调用
        """
        self.pipeline.append({'$project': fields})
        return self

    def execute(self) -> List[Dict]:
        """
        执行聚合查询

        Returns:
            List[Dict]: 聚合结果列表
        """
        return list(self.collection.aggregate(self.pipeline))


class BulkOperations:
    """
    批量操作工具
    提供高效的批量数据库操作
    """

    def __init__(self, collection):
        """
        初始化批量操作工具

        Args:
            collection: MongoDB集合对象
        """
        self.collection = collection
        self.operations = []

    def update_one(self, filter_query: Dict, update: Dict):
        """
        添加单个更新操作

        Args:
            filter_query: 过滤条件
            update: 更新文档

        Returns:
            BulkOperations: 返回self以支持链式调用
        """
        self.operations.append({
            'type': 'update_one',
            'filter': filter_query,
            'update': update
        })
        return self

    def update_many(self, filter_query: Dict, update: Dict):
        """
        添加批量更新操作

        Args:
            filter_query: 过滤条件
            update: 更新文档

        Returns:
            BulkOperations: 返回self以支持链式调用
        """
        self.operations.append({
            'type': 'update_many',
            'filter': filter_query,
            'update': update
        })
        return self

    def upsert_one(self, filter_query: Dict, update: Dict):
        """
        添加 upsert 操作

        Args:
            filter_query: 过滤条件
            update: 更新文档

        Returns:
            BulkOperations: 返回self以支持链式调用
        """
        self.operations.append({
            'type': 'upsert_one',
            'filter': filter_query,
            'update': update
        })
        return self

    def delete_one(self, filter_query: Dict):
        """
        添加单个删除操作

        Args:
            filter_query: 过滤条件

        Returns:
            BulkOperations: 返回self以支持链式调用
        """
        self.operations.append({
            'type': 'delete_one',
            'filter': filter_query
        })
        return self

    def execute(self) -> Dict:
        """
        执行批量操作

        Returns:
            Dict: 操作结果统计
        """
        from pymongo import UpdateOne, UpdateMany, DeleteOne

        prepared_ops = []
        for op in self.operations:
            if op['type'] == 'update_one':
                prepared_ops.append(
                    UpdateOne(op['filter'], op['update'])
                )
            elif op['type'] == 'update_many':
                prepared_ops.append(
                    UpdateMany(op['filter'], op['update'])
                )
            elif op['type'] == 'upsert_one':
                prepared_ops.append(
                    UpdateOne(op['filter'], op['update'], upsert=True)
                )
            elif op['type'] == 'delete_one':
                prepared_ops.append(
                    DeleteOne(op['filter'])
                )

        if prepared_ops:
            result = self.collection.bulk_write(prepared_ops)
            return {
                'inserted': result.inserted_count,
                'updated': result.modified_count,
                'upserted': result.upserted_count,
                'deleted': result.deleted_count
            }

        return {'inserted': 0, 'updated': 0, 'upserted': 0, 'deleted': 0}


def efficient_find(collection, query: Dict, projection: Optional[List] = None,
                   sort: Optional[List] = None, page: int = 1,
                   page_size: int = 20) -> Dict:
    """
    高效的查询函数

    Args:
        collection: MongoDB集合
        query: 查询条件
        projection: 返回字段列表
        sort: 排序字段
        page: 页码
        page_size: 每页数量

    Returns:
        Dict: 包含 items 和 pagination 的字典
    """
    # 构建投影
    proj = {'_id': 1}
    if projection:
        for field in projection:
            proj[field] = 1

    # 计算偏移
    skip = (page - 1) * page_size

    # 执行查询
    cursor = collection.find(query, proj)

    if sort:
        cursor = cursor.sort(sort)

    cursor = cursor.skip(skip).limit(page_size)
    items = list(cursor)

    # 获取总数
    total = collection.count_documents(query)

    return {
        'items': items,
        'pagination': {
            'total': total,
            'page': page,
            'page_size': page_size,
            'total_pages': (total + page_size - 1) // page_size
        }
    }


def create_index_if_not_exists(collection, index_name: str,
                                keys: List[tuple], **kwargs):
    """
    创建索引（如果不存在）

    Args:
        collection: MongoDB集合
        index_name: 索引名称
        keys: 索引键列表
        **kwargs: 其他索引选项
    """
    existing_indexes = collection.index_information()
    if index_name not in existing_indexes:
        collection.create_index(keys, name=index_name, **kwargs)
        return True
    return False


def optimize_query_with_hint(collection, query: Dict, hint_index: str,
                             projection: Optional[Dict] = None) -> List[Dict]:
    """
    使用提示索引优化查询

    Args:
        collection: MongoDB集合
        query: 查询条件
        hint_index: 索引名称
        projection: 投影

    Returns:
        List[Dict]: 查询结果
    """
    cursor = collection.find(query, projection).hint(hint_index)
    return list(cursor)
