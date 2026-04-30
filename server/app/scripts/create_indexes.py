#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
MongoDB索引创建脚本

此脚本用于在数据库初始化或维护时运行，创建所有必要的索引以提升查询性能。

使用方法:
    python -m app.scripts.create_indexes

作者: Liquor Supply Chain Team
创建日期: 2026-04-02
"""

import sys
import os
from datetime import datetime

# 添加项目根目录到Python路径
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pymongo import ASCENDING, DESCENDING
from app.utils.db import get_db


def create_sales_records_indexes(collection):
    """
    为 sales_records 集合创建索引

    索引包括:
    - sale_date: 日期范围查询
    - product_code: 商品筛选
    - warehouse_id: 仓库筛选
    - 复合索引用于常见查询组合
    - 唯一索引防止重复
    """
    indexes = [
        # 单字段索引
        ([('sale_date', DESCENDING)], 'idx_sales_date'),
        ([('product_code', ASCENDING)], 'idx_product_code'),
        ([('warehouse_id', ASCENDING)], 'idx_warehouse_id'),

        # 复合索引
        ([('sale_date', DESCENDING), ('product_code', ASCENDING)], 'idx_date_product'),
        ([('sale_date', DESCENDING), ('warehouse_id', ASCENDING)], 'idx_date_warehouse'),

        # 唯一索引
        ([('product_code', ASCENDING), ('sale_date', ASCENDING)], 'unique_product_date'),
    ]

    created = []
    for fields, index_name in indexes:
        try:
            # 检查索引是否已存在
            existing_indexes = collection.index_information()
            if index_name in existing_indexes:
                print(f"  - 索引 {index_name} 已存在，跳过")
                continue

            # 创建索引
            is_unique = 'unique' in index_name
            collection.create_index(fields, name=index_name, unique=is_unique, background=True)
            created.append(index_name)
            print(f"  ✓ 已创建索引: {index_name} - 字段: {fields}")
        except Exception as e:
            print(f"  ✗ 创建索引 {index_name} 失败: {e}")

    return created


def create_products_indexes(collection):
    """
    为 products 集合创建索引
    """
    indexes = [
        ([('code', ASCENDING)], 'unique_product_code'),
        ([('category', ASCENDING)], 'idx_category'),
    ]

    created = []
    for fields, index_name in indexes:
        try:
            existing_indexes = collection.index_information()
            if index_name in existing_indexes:
                print(f"  - 索引 {index_name} 已存在，跳过")
                continue

            is_unique = 'unique' in index_name
            collection.create_index(fields, name=index_name, unique=is_unique, background=True)
            created.append(index_name)
            print(f"  ✓ 已创建索引: {index_name} - 字段: {fields}")
        except Exception as e:
            print(f"  ✗ 创建索引 {index_name} 失败: {e}")

    return created


def create_inventory_indexes(collection):
    """
    为 inventory 集合创建索引
    """
    indexes = [
        ([('product_code', ASCENDING)], 'idx_product_code'),
        ([('warehouse_id', ASCENDING)], 'idx_warehouse_id'),
        ([('product_code', ASCENDING), ('warehouse_id', ASCENDING)], 'unique_product_warehouse'),
        ([('current_stock', ASCENDING)], 'idx_current_stock'),
        ([('current_stock', ASCENDING), ('safety_stock', ASCENDING)], 'idx_stock_levels'),
    ]

    created = []
    for fields, index_name in indexes:
        try:
            existing_indexes = collection.index_information()
            if index_name in existing_indexes:
                print(f"  - 索引 {index_name} 已存在，跳过")
                continue

            is_unique = 'unique' in index_name
            collection.create_index(fields, name=index_name, unique=is_unique, background=True)
            created.append(index_name)
            print(f"  ✓ 已创建索引: {index_name} - 字段: {fields}")
        except Exception as e:
            print(f"  ✗ 创建索引 {index_name} 失败: {e}")

    return created


def create_users_indexes(collection):
    """
    为 users 集合创建索引
    """
    indexes = [
        ([('username', ASCENDING)], 'unique_username'),
        ([('email', ASCENDING)], 'unique_email'),
    ]

    created = []
    for fields, index_name in indexes:
        try:
            existing_indexes = collection.index_information()
            if index_name in existing_indexes:
                print(f"  - 索引 {index_name} 已存在，跳过")
                continue

            is_unique = 'unique' in index_name
            collection.create_index(fields, name=index_name, unique=is_unique, background=True)
            created.append(index_name)
            print(f"  ✓ 已创建索引: {index_name} - 字段: {fields}")
        except Exception as e:
            print(f"  ✗ 创建索引 {index_name} 失败: {e}")

    return created


def create_activity_logs_indexes(collection):
    """
    为 activity_logs 集合创建索引
    """
    indexes = [
        ([('user_id', ASCENDING)], 'idx_user_id'),
        ([('action', ASCENDING)], 'idx_action'),
        ([('created_at', DESCENDING)], 'idx_created_at'),
    ]

    created = []
    for fields, index_name in indexes:
        try:
            existing_indexes = collection.index_information()
            if index_name in existing_indexes:
                print(f"  - 索引 {index_name} 已存在，跳过")
                continue

            collection.create_index(fields, name=index_name, background=True)
            created.append(index_name)
            print(f"  ✓ 已创建索引: {index_name} - 字段: {fields}")
        except Exception as e:
            print(f"  ✗ 创建索引 {index_name} 失败: {e}")

    return created


def create_indexes():
    """
    创建所有必要的索引

    遍历所有集合并创建相应的索引。
    索引创建采用后台模式，不影响数据库的正常操作。
    """
    print("=" * 60)
    print("MongoDB索引创建脚本")
    print(f"执行时间: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print("=" * 60)

    db = get_db()

    if db is None:
        print("\n✗ 错误: 无法连接到数据库")
        print("请确保 MongoDB 服务已启动并且连接配置正确")
        return False

    print("\n开始创建索引...\n")

    # 统计信息
    total_indexes = 0
    collections_processed = 0

    # 定义所有集合及其索引创建函数
    collection_handlers = {
        'sales_records': create_sales_records_indexes,
        'products': create_products_indexes,
        'inventory': create_inventory_indexes,
        'users': create_users_indexes,
        'activity_logs': create_activity_logs_indexes,
    }

    for collection_name, handler_func in collection_handlers.items():
        print(f"\n[{collection_name}]")
        print("-" * 40)

        if collection_name not in db.list_collection_names():
            print(f"  ⚠ 集合 {collection_name} 不存在，跳过")
            continue

        collection = db[collection_name]
        created = handler_func(collection)
        total_indexes += len(created)
        collections_processed += 1

        if not created:
            print("  - 所有索引已存在或创建失败")

    print("\n" + "=" * 60)
    print(f"索引创建完成!")
    print(f"处理的集合数: {collections_processed}")
    print(f"新建索引数: {total_indexes}")
    print("=" * 60)

    return True


def show_existing_indexes():
    """
    显示所有集合的现有索引
    """
    print("\n" + "=" * 60)
    print("现有索引列表")
    print("=" * 60)

    db = get_db()

    if db is None:
        print("\n✗ 错误: 无法连接到数据库")
        return False

    collections = [
        'sales_records',
        'products',
        'inventory',
        'users',
        'activity_logs'
    ]

    for collection_name in collections:
        if collection_name not in db.list_collection_names():
            continue

        collection = db[collection_name]
        print(f"\n[{collection_name}]")
        print("-" * 40)

        indexes = collection.list_indexes()
        for idx in indexes:
            print(f"  - {idx['name']}: {idx['key']}")

    print("\n" + "=" * 60)


if __name__ == '__main__':
    import argparse

    parser = argparse.ArgumentParser(description='MongoDB索引管理脚本')
    parser.add_argument('--show', action='store_true', help='显示现有索引')
    parser.add_argument('--create', action='store_true', default=True, help='创建索引（默认）')
    args = parser.parse_args()

    if args.show:
        show_existing_indexes()
    else:
        success = create_indexes()
        if success:
            print("\n✓ 所有索引创建成功!")
            sys.exit(0)
        else:
            print("\n✗ 索引创建失败，请检查错误信息")
            sys.exit(1)
