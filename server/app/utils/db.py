from pymongo import MongoClient, ASCENDING, DESCENDING
from app.config import Config

mongo_client = None
db = None

def init_db(app):
    global mongo_client, db

    mongo_client = MongoClient(
        Config.MONGO_URI,
        maxPoolSize=Config.MONGO_MAX_POOL_SIZE,
        minPoolSize=Config.MONGO_MIN_POOL_SIZE,
        connectTimeoutMS=Config.MONGO_CONNECT_TIMEOUT_MS,
        serverSelectionTimeoutMS=Config.MONGO_SERVER_SELECTION_TIMEOUT_MS,
        socketTimeoutMS=Config.MONGO_SOCKET_TIMEOUT_MS,
        maxIdleTimeMS=Config.MONGO_MAX_IDLE_TIME_MS
    )
    db = mongo_client.get_database()

    app.logger.info(f"MongoDB连接池已初始化: maxPoolSize={Config.MONGO_MAX_POOL_SIZE}, minPoolSize={Config.MONGO_MIN_POOL_SIZE}")

    # === 用户集合索引 ===
    try:
        db.users.create_index('username', unique=True, background=True)
    except Exception:
        pass
    try:
        db.users.create_index('email', unique=True, background=True)
    except Exception:
        pass
    try:
        db.users.create_index([('locked_until', ASCENDING)], background=True, sparse=True)
    except Exception:
        pass

    # === 产品集合索引 ===
    try:
        db.products.create_index('product_code', unique=True, background=True)
    except Exception:
        pass
    try:
        db.products.create_index([('category', ASCENDING), ('is_active', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.products.create_index([('created_at', DESCENDING)], background=True)
    except Exception:
        pass

    # === 客户集合索引 ===
    try:
        db.customers.create_index('phone', unique=True, background=True)
    except Exception:
        pass
    try:
        db.customers.create_index([('member_level', ASCENDING), ('is_active', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.customers.create_index('email', unique=True, background=True)
    except Exception:
        pass

    # === 供应商集合索引 ===
    try:
        db.suppliers.create_index('phone', unique=True, background=True)
    except Exception:
        pass
    try:
        db.suppliers.create_index([('is_active', ASCENDING), ('created_at', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.suppliers.create_index('email', background=True)
    except Exception:
        pass

    # === 库存日志集合索引 ===
    try:
        db.inventory_logs.create_index([('product_code', ASCENDING), ('warehouse_id', ASCENDING), ('log_type', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.inventory_logs.create_index([('product_code', ASCENDING), ('created_at', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.inventory_logs.create_index([('log_type', ASCENDING), ('created_at', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.inventory_logs.create_index([('warehouse_id', ASCENDING), ('log_type', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.inventory_logs.create_index([('created_at', DESCENDING)], background=True)
    except Exception:
        pass

    # === 销售记录集合索引 ===
    try:
        db.sales_records.create_index([('product_code', ASCENDING), ('sale_date', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.sales_records.create_index([('sale_date', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.sales_records.create_index([('warehouse_id', ASCENDING), ('sale_date', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.sales_records.create_index([('created_at', DESCENDING)], background=True)
    except Exception:
        pass

    # === 预测集合索引 ===
    try:
        db.forecasts.create_index([('product_code', ASCENDING), ('forecast_period', ASCENDING)], unique=True, background=True)
    except Exception:
        pass
    try:
        db.forecasts.create_index([('created_at', DESCENDING)], background=True)
    except Exception:
        pass

    # === 仓库集合索引 ===
    try:
        db.warehouses.create_index('warehouse_code', unique=True, background=True)
    except Exception:
        pass
    try:
        db.warehouses.create_index([('city', ASCENDING), ('is_active', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.warehouses.create_index([('created_at', DESCENDING)], background=True)
    except Exception:
        pass

    # === 调拨记录集合索引 ===
    try:
        db.transfers.create_index([('status', ASCENDING), ('created_at', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.transfers.create_index([('from_warehouse_id', ASCENDING), ('to_warehouse_id', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.transfers.create_index([('product_code', ASCENDING), ('status', ASCENDING)], background=True)
    except Exception:
        pass

    # === 库存集合索引 ===
    try:
        db.inventory.create_index([('warehouse_id', ASCENDING), ('product_id', ASCENDING)], unique=True, background=True)
    except Exception:
        pass
    try:
        db.inventory.create_index([('product_code', ASCENDING), ('warehouse_id', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.inventory.create_index([('warehouse_id', ASCENDING), ('reorder_point', ASCENDING)], background=True)
    except Exception:
        pass

    # === 活动日志集合索引 ===
    try:
        db.activity_logs.create_index([('user_id', ASCENDING), ('created_at', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.activity_logs.create_index([('action', ASCENDING), ('created_at', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.activity_logs.create_index([('created_at', DESCENDING)], background=True)
    except Exception:
        pass

    # === 采购订单集合索引 ===
    try:
        db.purchase_orders.create_index([('status', ASCENDING), ('created_at', DESCENDING)], background=True)
    except Exception:
        pass
    try:
        db.purchase_orders.create_index([('supplier_id', ASCENDING), ('warehouse_id', ASCENDING)], background=True)
    except Exception:
        pass
    try:
        db.purchase_orders.create_index([('created_at', DESCENDING)], background=True)
    except Exception:
        pass

def get_db():
    return db
