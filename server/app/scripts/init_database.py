"""
数据库索引初始化脚本
创建所有必要的索引以提升查询性能
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))

from pymongo import MongoClient, ASCENDING, DESCENDING
from app.config import Config
import logging

logger = logging.getLogger(__name__)


def create_indexes():
    """创建所有必要的数据库索引"""
    client = MongoClient(Config.MONGO_URI)
    db = client.get_database()
    
    indexes_created = []
    
    # 1. inventory_logs 集合索引
    print("创建 inventory_logs 索引...")
    
    try:
        db.inventory_logs.create_index(
            [("product_code", ASCENDING), ("warehouse_id", ASCENDING)],
            name="idx_product_warehouse"
        )
        indexes_created.append("inventory_logs.idx_product_warehouse")
        print("  ✓ idx_product_warehouse")
    except Exception as e:
        print(f"  ✗ idx_product_warehouse: {e}")
    
    try:
        db.inventory_logs.create_index(
            [("created_at", DESCENDING)],
            name="idx_created_at"
        )
        indexes_created.append("inventory_logs.idx_created_at")
        print("  ✓ idx_created_at")
    except Exception as e:
        print(f"  ✗ idx_created_at: {e}")
    
    try:
        db.inventory_logs.create_index(
            [("type", ASCENDING), ("created_at", DESCENDING)],
            name="idx_type_created"
        )
        indexes_created.append("inventory_logs.idx_type_created")
        print("  ✓ idx_type_created")
    except Exception as e:
        print(f"  ✗ idx_type_created: {e}")
    
    try:
        db.inventory_logs.create_index(
            [("warehouse_id", ASCENDING), ("type", ASCENDING)],
            name="idx_warehouse_type"
        )
        indexes_created.append("inventory_logs.idx_warehouse_type")
        print("  ✓ idx_warehouse_type")
    except Exception as e:
        print(f"  ✗ idx_warehouse_type: {e}")
    
    try:
        db.inventory_logs.create_index(
            [("product_code", ASCENDING), ("created_at", DESCENDING)],
            name="idx_product_created"
        )
        indexes_created.append("inventory_logs.idx_product_created")
        print("  ✓ idx_product_created")
    except Exception as e:
        print(f"  ✗ idx_product_created: {e}")
    
    # 2. products 集合索引
    print("\n创建 products 索引...")
    
    try:
        db.products.create_index(
            [("product_code", ASCENDING)],
            unique=True,
            name="idx_product_code_unique"
        )
        indexes_created.append("products.idx_product_code_unique")
        print("  ✓ idx_product_code_unique")
    except Exception as e:
        print(f"  ✗ idx_product_code_unique: {e}")
    
    try:
        db.products.create_index(
            [("category", ASCENDING), ("is_active", ASCENDING)],
            name="idx_category_active"
        )
        indexes_created.append("products.idx_category_active")
        print("  ✓ idx_category_active")
    except Exception as e:
        print(f"  ✗ idx_category_active: {e}")
    
    try:
        db.products.create_index(
            [("brand", ASCENDING)],
            name="idx_brand"
        )
        indexes_created.append("products.idx_brand")
        print("  ✓ idx_brand")
    except Exception as e:
        print(f"  ✗ idx_brand: {e}")
    
    # 3. inventory 集合索引
    print("\n创建 inventory 索引...")
    
    try:
        db.inventory.create_index(
            [("warehouse_id", ASCENDING), ("product_code", ASCENDING)],
            unique=True,
            name="idx_warehouse_product_unique"
        )
        indexes_created.append("inventory.idx_warehouse_product_unique")
        print("  ✓ idx_warehouse_product_unique")
    except Exception as e:
        print(f"  ✗ idx_warehouse_product_unique: {e}")
    
    try:
        db.inventory.create_index(
            [("warehouse_id", ASCENDING)],
            name="idx_warehouse"
        )
        indexes_created.append("inventory.idx_warehouse")
        print("  ✓ idx_warehouse")
    except Exception as e:
        print(f"  ✗ idx_warehouse: {e}")
    
    try:
        db.inventory.create_index(
            [("reorder_point", ASCENDING)],
            name="idx_reorder_point"
        )
        indexes_created.append("inventory.idx_reorder_point")
        print("  ✓ idx_reorder_point")
    except Exception as e:
        print(f"  ✗ idx_reorder_point: {e}")
    
    # 4. sales_records 集合索引
    print("\n创建 sales_records 索引...")
    
    try:
        db.sales_records.create_index(
            [("sale_date", DESCENDING)],
            name="idx_sale_date"
        )
        indexes_created.append("sales_records.idx_sale_date")
        print("  ✓ idx_sale_date")
    except Exception as e:
        print(f"  ✗ idx_sale_date: {e}")
    
    try:
        db.sales_records.create_index(
            [("product_code", ASCENDING), ("sale_date", DESCENDING)],
            name="idx_product_sale_date"
        )
        indexes_created.append("sales_records.idx_product_sale_date")
        print("  ✓ idx_product_sale_date")
    except Exception as e:
        print(f"  ✗ idx_product_sale_date: {e}")
    
    try:
        db.sales_records.create_index(
            [("warehouse_id", ASCENDING), ("sale_date", DESCENDING)],
            name="idx_warehouse_sale_date"
        )
        indexes_created.append("sales_records.idx_warehouse_sale_date")
        print("  ✓ idx_warehouse_sale_date")
    except Exception as e:
        print(f"  ✗ idx_warehouse_sale_date: {e}")
    
    try:
        db.sales_records.create_index(
            [("sale_number", ASCENDING)],
            unique=True,
            sparse=True,
            name="idx_sale_number_unique"
        )
        indexes_created.append("sales_records.idx_sale_number_unique")
        print("  ✓ idx_sale_number_unique")
    except Exception as e:
        print(f"  ✗ idx_sale_number_unique: {e}")
    
    # 5. warehouses 集合索引
    print("\n创建 warehouses 索引...")
    
    try:
        db.warehouses.create_index(
            [("warehouse_id", ASCENDING)],
            unique=True,
            name="idx_warehouse_id_unique"
        )
        indexes_created.append("warehouses.idx_warehouse_id_unique")
        print("  ✓ idx_warehouse_id_unique")
    except Exception as e:
        print(f"  ✗ idx_warehouse_id_unique: {e}")
    
    # 6. suppliers 集合索引
    print("\n创建 suppliers 索引...")
    
    try:
        db.suppliers.create_index(
            [("supplier_id", ASCENDING)],
            unique=True,
            name="idx_supplier_id_unique"
        )
        indexes_created.append("suppliers.idx_supplier_id_unique")
        print("  ✓ idx_supplier_id_unique")
    except Exception as e:
        print(f"  ✗ idx_supplier_id_unique: {e}")
    
    # 7. customers 集合索引
    print("\n创建 customers 索引...")
    
    try:
        db.customers.create_index(
            [("customer_id", ASCENDING)],
            unique=True,
            name="idx_customer_id_unique"
        )
        indexes_created.append("customers.idx_customer_id_unique")
        print("  ✓ idx_customer_id_unique")
    except Exception as e:
        print(f"  ✗ idx_customer_id_unique: {e}")
    
    # 8. activity_logs 集合索引
    print("\n创建 activity_logs 索引...")
    
    try:
        db.activity_logs.create_index(
            [("user_id", ASCENDING), ("created_at", DESCENDING)],
            name="idx_user_created"
        )
        indexes_created.append("activity_logs.idx_user_created")
        print("  ✓ idx_user_created")
    except Exception as e:
        print(f"  ✗ idx_user_created: {e}")
    
    try:
        db.activity_logs.create_index(
            [("action", ASCENDING), ("created_at", DESCENDING)],
            name="idx_action_created"
        )
        indexes_created.append("activity_logs.idx_action_created")
        print("  ✓ idx_action_created")
    except Exception as e:
        print(f"  ✗ idx_action_created: {e}")
    
    try:
        db.activity_logs.create_index(
            [("resource_type", ASCENDING), ("created_at", DESCENDING)],
            name="idx_resource_created"
        )
        indexes_created.append("activity_logs.idx_resource_created")
        print("  ✓ idx_resource_created")
    except Exception as e:
        print(f"  ✗ idx_resource_created: {e}")
    
    # 9. users 集合索引
    print("\n创建 users 索引...")
    
    try:
        db.users.create_index(
            [("username", ASCENDING)],
            unique=True,
            name="idx_username_unique"
        )
        indexes_created.append("users.idx_username_unique")
        print("  ✓ idx_username_unique")
    except Exception as e:
        print(f"  ✗ idx_username_unique: {e}")
    
    try:
        db.users.create_index(
            [("email", ASCENDING)],
            unique=True,
            sparse=True,
            name="idx_email_unique"
        )
        indexes_created.append("users.idx_email_unique")
        print("  ✓ idx_email_unique")
    except Exception as e:
        print(f"  ✗ idx_email_unique: {e}")
    
    # 10. purchase_orders 集合索引
    print("\n创建 purchase_orders 索引...")
    
    try:
        db.purchase_orders.create_index(
            [("order_number", ASCENDING)],
            unique=True,
            name="idx_order_number_unique"
        )
        indexes_created.append("purchase_orders.idx_order_number_unique")
        print("  ✓ idx_order_number_unique")
    except Exception as e:
        print(f"  ✗ idx_order_number_unique: {e}")
    
    try:
        db.purchase_orders.create_index(
            [("status", ASCENDING), ("created_at", DESCENDING)],
            name="idx_status_created"
        )
        indexes_created.append("purchase_orders.idx_status_created")
        print("  ✓ idx_status_created")
    except Exception as e:
        print(f"  ✗ idx_status_created: {e}")
    
    # 11. transfers 集合索引
    print("\n创建 transfers 索引...")
    
    try:
        db.transfers.create_index(
            [("transfer_number", ASCENDING)],
            unique=True,
            name="idx_transfer_number_unique"
        )
        indexes_created.append("transfers.idx_transfer_number_unique")
        print("  ✓ idx_transfer_number_unique")
    except Exception as e:
        print(f"  ✗ idx_transfer_number_unique: {e}")
    
    try:
        db.transfers.create_index(
            [("status", ASCENDING), ("created_at", DESCENDING)],
            name="idx_transfer_status"
        )
        indexes_created.append("transfers.idx_transfer_status")
        print("  ✓ idx_transfer_status")
    except Exception as e:
        print(f"  ✗ idx_transfer_status: {e}")
    
    # 12. forecasts 集合索引
    print("\n创建 forecasts 索引...")
    
    try:
        db.forecasts.create_index(
            [("product_code", ASCENDING), ("warehouse_id", ASCENDING), ("forecast_date", DESCENDING)],
            name="idx_forecast_composite"
        )
        indexes_created.append("forecasts.idx_forecast_composite")
        print("  ✓ idx_forecast_composite")
    except Exception as e:
        print(f"  ✗ idx_forecast_composite: {e}")
    
    # 打印索引统计
    print("\n" + "=" * 60)
    print(f"索引创建完成！共创建 {len(indexes_created)} 个索引")
    print("=" * 60)
    
    # 列出所有索引
    print("\n已创建的索引列表:")
    for idx in sorted(indexes_created):
        print(f"  • {idx}")
    
    client.close()
    return indexes_created


def verify_indexes():
    """验证索引创建情况"""
    client = MongoClient(Config.MONGO_URI)
    db = client.get_database()
    
    print("\n验证索引...")
    
    collections = [
        'inventory_logs', 'products', 'inventory', 'sales_records',
        'warehouses', 'suppliers', 'customers', 'activity_logs',
        'users', 'purchase_orders', 'transfers', 'forecasts'
    ]
    
    for coll_name in collections:
        coll = db[coll_name]
        indexes = list(coll.list_indexes())
        print(f"\n{coll_name}: {len(indexes)} 个索引")
        for idx in indexes:
            name = idx.get('name', 'unknown')
            key = idx.get('key', {})
            unique = idx.get('unique', False)
            unique_str = " (unique)" if unique else ""
            print(f"  - {name}{unique_str}: {dict(key)}")
    
    client.close()


if __name__ == '__main__':
    print("=" * 60)
    print("数据库索引初始化工具")
    print("=" * 60)
    
    create_indexes()
    verify_indexes()
    
    print("\n" + "=" * 60)
    print("初始化完成！")
    print("=" * 60)
