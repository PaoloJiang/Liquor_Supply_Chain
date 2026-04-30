from datetime import datetime
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class InventoryLog:
    LOG_TYPES = ['in', 'out', 'transfer', 'batch']

    @staticmethod
    def create(log_type, product_id, product_code, warehouse_id, warehouse_name,
               quantity, unit, unit_cost, total_amount, reference_no, operator_id,
               operator_name, batch_no=None, expiry_date=None, remarks=''):
        db = get_db()
        log = {
            'log_type': log_type,
            'product_id': str(product_id),
            'product_code': product_code,
            'warehouse_id': warehouse_id,
            'warehouse_name': warehouse_name,
            'quantity': quantity,
            'unit': unit,
            'unit_cost': float(unit_cost),
            'total_amount': float(total_amount),
            'reference_no': reference_no,
            'batch_no': batch_no,
            'expiry_date': expiry_date,
            'operator_id': str(operator_id),
            'operator_name': operator_name,
            'remarks': remarks,
            'created_at': datetime.utcnow()
        }
        result = db.inventory_logs.insert_one(log)
        log['_id'] = result.inserted_id
        return serialize_doc(log)

    @staticmethod
    def find_by_product(product_code, skip=0, limit=50):
        db = get_db()
        logs = list(
            db.inventory_logs.find({'product_code': product_code})
            .sort('created_at', -1)
            .skip(skip)
            .limit(limit)
        )
        return serialize_doc(logs)

    @staticmethod
    def find_all(skip=0, limit=50, log_type=None, product_code=None):
        db = get_db()
        query = {}
        if log_type:
            query['log_type'] = log_type
        if product_code:
            query['product_code'] = product_code
        logs = list(
            db.inventory_logs.find(query)
            .sort('created_at', -1)
            .skip(skip)
            .limit(limit)
        )
        return serialize_doc(logs)

    @staticmethod
    def count(log_type=None, product_code=None):
        db = get_db()
        query = {}
        if log_type:
            query['log_type'] = log_type
        if product_code:
            query['product_code'] = product_code
        return db.inventory_logs.count_documents(query)

    @staticmethod
    def get_current_stock(product_code, warehouse_id='WH-001'):
        db = get_db()
        pipeline = [
            {'$match': {'product_code': product_code, 'warehouse_id': warehouse_id}},
            {'$group': {
                '_id': '$product_code',
                'total_in': {'$sum': {'$cond': [{'$eq': ['$log_type', 'in']}, '$quantity', 0]}},
                'total_out': {'$sum': {'$cond': [{'$eq': ['$log_type', 'out']}, '$quantity', 0]}}
            }}
        ]
        result = list(db.inventory_logs.aggregate(pipeline))
        if result:
            return result[0]['total_in'] - result[0]['total_out']
        return 0
