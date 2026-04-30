from datetime import datetime, timedelta
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class Inventory:
    @staticmethod
    def get_or_create(warehouse_id, product_id, product_code):
        db = get_db()
        inventory = db.inventory.find_one({
            'warehouse_id': warehouse_id,
            'product_id': str(product_id)
        })

        if not inventory:
            inventory = {
                'warehouse_id': warehouse_id,
                'product_id': str(product_id),
                'product_code': product_code,
                'current_stock': 0,
                'reserved_stock': 0,
                'in_transit_stock': 0,
                'available_stock': 0,
                'safety_stock': 0,
                'reorder_point': 0,
                'last_updated': datetime.utcnow(),
                'created_at': datetime.utcnow()
            }
            result = db.inventory.insert_one(inventory)
            inventory['_id'] = result.inserted_id

        return serialize_doc(inventory)

    @staticmethod
    def update_stock(warehouse_id, product_id, product_code, quantity_change, change_type='in'):
        """
        更新库存（优化版本 - 原子操作避免竞态条件）

        使用 $inc 和条件更新确保并发安全
        """
        db = get_db()

        # 如果库存记录不存在，先创建
        inventory = Inventory.get_or_create(warehouse_id, product_id, product_code)

        if change_type == 'in':
            # 入库：使用原子递增
            result = db.inventory.find_one_and_update(
                {'_id': inventory['_id']},
                {
                    '$inc': {'current_stock': quantity_change},
                    '$set': {
                        'available_stock': inventory['current_stock'] + quantity_change - inventory.get('reserved_stock', 0) - inventory.get('in_transit_stock', 0),
                        'last_updated': datetime.utcnow()
                    }
                },
                return_document=True
            )

        elif change_type == 'out':
            # 出库：使用条件更新，确保库存不会变为负数
            result = db.inventory.find_one_and_update(
                {
                    '_id': inventory['_id'],
                    'current_stock': {'$gte': quantity_change}  # 条件：库存足够
                },
                {
                    '$inc': {'current_stock': -quantity_change},
                    '$set': {
                        'available_stock': inventory['current_stock'] - quantity_change - inventory.get('reserved_stock', 0) - inventory.get('in_transit_stock', 0),
                        'last_updated': datetime.utcnow()
                    }
                },
                return_document=True
            )

            if not result:
                raise ValueError(f'Insufficient stock. Current: {inventory["current_stock"]}, Requested: {quantity_change}')

        elif change_type == 'reserve':
            # 预留：使用原子递增
            result = db.inventory.find_one_and_update(
                {'_id': inventory['_id']},
                {
                    '$inc': {'reserved_stock': quantity_change},
                    '$set': {
                        'available_stock': inventory['current_stock'] - (inventory.get('reserved_stock', 0) + quantity_change) - inventory.get('in_transit_stock', 0),
                        'last_updated': datetime.utcnow()
                    }
                },
                return_document=True
            )

        elif change_type == 'unreserve':
            # 释放预留
            result = db.inventory.find_one_and_update(
                {
                    '_id': inventory['_id'],
                    'reserved_stock': {'$gte': quantity_change}
                },
                {
                    '$inc': {'reserved_stock': -quantity_change},
                    '$set': {
                        'available_stock': inventory['current_stock'] - (inventory.get('reserved_stock', 0) - quantity_change) - inventory.get('in_transit_stock', 0),
                        'last_updated': datetime.utcnow()
                    }
                },
                return_document=True
            )

            if not result:
                raise ValueError('Cannot unreserve more than reserved')

        elif change_type == 'in_transit':
            # 在途
            result = db.inventory.find_one_and_update(
                {'_id': inventory['_id']},
                {
                    '$inc': {'in_transit_stock': quantity_change},
                    '$set': {'last_updated': datetime.utcnow()}
                },
                return_document=True
            )

        elif change_type == 'receive_transit':
            # 接收在途
            result = db.inventory.find_one_and_update(
                {
                    '_id': inventory['_id'],
                    'in_transit_stock': {'$gte': quantity_change}
                },
                {
                    '$inc': {
                        'current_stock': quantity_change,
                        'in_transit_stock': -quantity_change
                    },
                    '$set': {
                        'available_stock': (inventory['current_stock'] + quantity_change) - inventory.get('reserved_stock', 0) - (inventory.get('in_transit_stock', 0) - quantity_change),
                        'last_updated': datetime.utcnow()
                    }
                },
                return_document=True
            )

            if not result:
                raise ValueError('Insufficient in-transit stock')

        else:
            raise ValueError(f'Unknown change_type: {change_type}')

        return result

    @staticmethod
    def find_by_id(inventory_id):
        db = get_db()
        return db.inventory.find_one({'_id': inventory_id})

    @staticmethod
    def find_by_warehouse_product(warehouse_id, product_id):
        db = get_db()
        return db.inventory.find_one({
            'warehouse_id': warehouse_id,
            'product_id': str(product_id)
        })

    @staticmethod
    def find_by_warehouse(warehouse_id, skip=0, limit=50, low_stock_only=False):
        db = get_db()
        query = {'warehouse_id': warehouse_id}
        if low_stock_only:
            query['$expr'] = {'$lt': ['$current_stock', '$reorder_point']}

        inventories = list(db.inventory.find(query).skip(skip).limit(limit))
        return serialize_doc(inventories)

    @staticmethod
    def find_all_warehouse_product(warehouse_id=None, skip=0, limit=100, low_stock_only=False):
        db = get_db()
        query = {}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id
        if low_stock_only:
            query['$expr'] = {'$lt': ['$current_stock', '$reorder_point']}

        inventories = list(db.inventory.find(query).skip(skip).limit(limit))
        return serialize_doc(inventories)

    @staticmethod
    def count(warehouse_id=None, low_stock_only=False):
        db = get_db()
        query = {}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id
        if low_stock_only:
            query['$expr'] = {'$lt': ['$current_stock', '$reorder_point']}
        return db.inventory.count_documents(query)

    @staticmethod
    def update_reorder_point(warehouse_id, product_id, reorder_point, safety_stock=None):
        db = get_db()
        update_data = {
            'reorder_point': reorder_point,
            'last_updated': datetime.utcnow()
        }
        if safety_stock is not None:
            update_data['safety_stock'] = safety_stock

        db.inventory.update_one(
            {'warehouse_id': warehouse_id, 'product_id': str(product_id)},
            {'$set': update_data}
        )

    @staticmethod
    def get_low_stock(warehouse_id=None, limit=50):
        db = get_db()
        query = {'$expr': {'$lt': ['$current_stock', '$reorder_point']}}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id

        inventories = list(db.inventory.find(query).limit(limit))
        return serialize_doc(inventories)

    @staticmethod
    def get_near_expiry(product_id, warehouse_id, days_threshold=30):
        db = get_db()
        threshold_date = datetime.utcnow() + timedelta(days=days_threshold)
        logs = list(db.inventory_logs.find({
            'product_id': str(product_id),
            'warehouse_id': warehouse_id,
            'expiry_date': {'$ne': None, '$lte': threshold_date}
        }).sort('expiry_date', 1))
        return serialize_doc(logs)
