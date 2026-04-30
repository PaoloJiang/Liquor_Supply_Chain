from datetime import datetime
from app.models.inventory import Inventory
from app.models.inventory_log import InventoryLog
from app.models.product import Product
from app.utils.db import get_db

class InventoryService:
    @staticmethod
    def record_purchase(warehouse_id, warehouse_name, product_code, quantity, unit_cost, expiry_date=None, operator_name='', remarks=''):
        product = Product.find_by_code(product_code)
        if not product:
            raise ValueError(f'Product not found: {product_code}')

        inventory = Inventory.update_stock(
            warehouse_id=warehouse_id,
            product_id=product['_id'],
            product_code=product_code,
            quantity_change=quantity,
            change_type='in'
        )

        log_data = {
            'type': 'purchase',
            'warehouse_id': warehouse_id,
            'warehouse_name': warehouse_name,
            'product_id': str(product['_id']),
            'product_code': product_code,
            'product_name': product.get('name', ''),
            'quantity': quantity,
            'unit_cost': unit_cost,
            'total_cost': quantity * unit_cost,
            'expiry_date': expiry_date,
            'operator_name': operator_name,
            'remarks': remarks,
            'reference_type': 'purchase',
            'created_at': datetime.utcnow()
        }
        InventoryLog.create(**log_data)

        return inventory

    @staticmethod
    def record_sale(warehouse_id, warehouse_name, product_code, quantity, unit_price, sale_type='retail', customer_name='', operator_name='', remarks=''):
        product = Product.find_by_code(product_code)
        if not product:
            raise ValueError(f'Product not found: {product_code}')

        inventory = Inventory.update_stock(
            warehouse_id=warehouse_id,
            product_id=product['_id'],
            product_code=product_code,
            quantity_change=quantity,
            change_type='out'
        )

        if inventory['current_stock'] < 0:
            Inventory.update_stock(
                warehouse_id, str(product['_id']), product_code,
                quantity, 'in'
            )
            raise ValueError(f'Insufficient stock for {product_code}. Available: {inventory["current_stock"] + quantity}')

        log_data = {
            'type': 'sale',
            'warehouse_id': warehouse_id,
            'warehouse_name': warehouse_name,
            'product_id': str(product['_id']),
            'product_code': product_code,
            'product_name': product.get('name', ''),
            'quantity': -quantity,
            'unit_price': unit_price,
            'total_amount': quantity * unit_price,
            'sale_type': sale_type,
            'customer_name': customer_name,
            'operator_name': operator_name,
            'remarks': remarks,
            'reference_type': 'sale',
            'created_at': datetime.utcnow()
        }
        InventoryLog.create(**log_data)

        return inventory

    @staticmethod
    def record_transfer_out(warehouse_id, warehouse_name, product_code, quantity, transfer_id, operator_name='', remarks=''):
        product = Product.find_by_code(product_code)
        if not product:
            raise ValueError(f'Product not found: {product_code}')

        inventory = Inventory.find_by_warehouse_product(warehouse_id, str(product['_id']))
        if not inventory or inventory['current_stock'] < quantity:
            available = inventory['current_stock'] if inventory else 0
            raise ValueError(f'Insufficient stock for transfer. Available: {available}, Requested: {quantity}')

        Inventory.update_stock(
            warehouse_id=warehouse_id,
            product_id=str(product['_id']),
            product_code=product_code,
            quantity_change=quantity,
            change_type='out'
        )

        Inventory.update_stock(
            warehouse_id=warehouse_id,
            product_id=str(product['_id']),
            product_code=product_code,
            quantity_change=quantity,
            change_type='in_transit'
        )

        log_data = {
            'type': 'transfer_out',
            'warehouse_id': warehouse_id,
            'warehouse_name': warehouse_name,
            'product_id': str(product['_id']),
            'product_code': product_code,
            'product_name': product.get('name', ''),
            'quantity': -quantity,
            'operator_name': operator_name,
            'remarks': f'Transfer ID: {transfer_id}',
            'reference_type': 'transfer',
            'reference_id': str(transfer_id),
            'created_at': datetime.utcnow()
        }
        InventoryLog.create(**log_data)

    @staticmethod
    def record_transfer_in(warehouse_id, warehouse_name, product_code, quantity, transfer_id, unit_cost=0, operator_name='', remarks=''):
        product = Product.find_by_code(product_code)
        if not product:
            raise ValueError(f'Product not found: {product_code}')

        Inventory.update_stock(
            warehouse_id=warehouse_id,
            product_id=str(product['_id']),
            product_code=product_code,
            quantity_change=quantity,
            change_type='receive_transit'
        )

        log_data = {
            'type': 'transfer_in',
            'warehouse_id': warehouse_id,
            'warehouse_name': warehouse_name,
            'product_id': str(product['_id']),
            'product_code': product_code,
            'product_name': product.get('name', ''),
            'quantity': quantity,
            'unit_cost': unit_cost,
            'total_cost': quantity * unit_cost,
            'operator_name': operator_name,
            'remarks': f'Transfer ID: {transfer_id}',
            'reference_type': 'transfer',
            'reference_id': str(transfer_id),
            'created_at': datetime.utcnow()
        }
        InventoryLog.create(**log_data)

    @staticmethod
    def get_inventory_status(warehouse_id=None, low_stock_only=False, skip=0, limit=50):
        """
        获取库存状态列表（优化版本 - 消除N+1查询）

        使用MongoDB $lookup 聚合替代循环查询
        """
        db = get_db()

        match_stage = {}

        if warehouse_id:
            match_stage['warehouse_id'] = warehouse_id

        if low_stock_only:
            match_stage['$expr'] = {'$lt': ['$current_stock', '$reorder_point']}

        # 使用聚合管道优化，避免N+1查询
        pipeline = [
            {'$match': match_stage},
            {'$skip': skip},
            {'$limit': limit},
            {
                '$lookup': {
                    'from': 'products',
                    'localField': 'product_id',
                    'foreignField': '_id',
                    'as': 'product_info'
                }
            },
            {'$unwind': {'path': '$product_info', 'preserveNullAndEmptyArrays': True}},
            {
                '$project': {
                    '_id': 1,
                    'product_id': 1,
                    'product_code': 1,
                    'product_name': '$product_info.name',
                    'category': '$product_info.category',
                    'alcohol_content': '$product_info.alcohol_content',
                    'volume_ml': '$product_info.volume_ml',
                    'shelf_life_days': '$product_info.shelf_life_days',
                    'warehouse_id': 1,
                    'current_stock': 1,
                    'reorder_point': 1,
                    'last_updated': 1,
                    'updated_at': 1
                }
            },
            {'$sort': {'product_code': 1}}
        ]

        return list(db.inventory.aggregate(pipeline))

    @staticmethod
    def get_low_stock_items(warehouse_id=None, limit=50):
        return Inventory.get_low_stock(warehouse_id=warehouse_id, limit=limit)
