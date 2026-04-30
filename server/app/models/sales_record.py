from datetime import datetime
import random
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class SalesRecord:
    SALE_TYPES = ['retail', 'wholesale', 'batch']
    PAYMENT_METHODS = ['alipay', 'wechat', 'cash', 'card']
    CUSTOMER_TYPES = ['vip', 'regular', 'guest']

    @staticmethod
    def _generate_sale_number():
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        random_suffix = ''.join(random.choices('0123456789', k=6))
        return f'SALE-{timestamp}-{random_suffix}'

    @staticmethod
    def create(sale_type, product_id, product_code, product_name, warehouse_id,
               store_id, store_name, quantity, unit_price, total_amount,
               discount, actual_amount, payment_method, customer_type,
               salesperson_id, salesperson_name, sale_date=None):
        db = get_db()
        record = {
            'sale_number': SalesRecord._generate_sale_number(),
            'sale_type': sale_type,
            'product_id': str(product_id),
            'product_code': product_code,
            'product_name': product_name,
            'warehouse_id': warehouse_id,
            'store_id': store_id,
            'store_name': store_name,
            'quantity': quantity,
            'unit_price': float(unit_price),
            'total_amount': float(total_amount),
            'discount': float(discount),
            'actual_amount': float(actual_amount),
            'payment_method': payment_method,
            'customer_type': customer_type,
            'salesperson_id': str(salesperson_id),
            'salesperson_name': salesperson_name,
            'sale_date': sale_date or datetime.utcnow(),
            'created_at': datetime.utcnow()
        }
        result = db.sales_records.insert_one(record)
        record['_id'] = result.inserted_id
        return serialize_doc(record)

    @staticmethod
    def find_by_id(record_id):
        db = get_db()
        return db.sales_records.find_one({'_id': record_id})

    @staticmethod
    def find_all(skip=0, limit=50, product_code=None, sale_type=None,
                 start_date=None, end_date=None):
        db = get_db()
        query = {}
        if product_code:
            query['product_code'] = product_code
        if sale_type:
            query['sale_type'] = sale_type
        if start_date or end_date:
            query['sale_date'] = {}
            if start_date:
                query['sale_date']['$gte'] = start_date
            if end_date:
                query['sale_date']['$lte'] = end_date
        records = list(
            db.sales_records.find(query)
            .sort('sale_date', -1)
            .skip(skip)
            .limit(limit)
        )
        return serialize_doc(records)

    @staticmethod
    def count(product_code=None, sale_type=None, start_date=None, end_date=None):
        db = get_db()
        query = {}
        if product_code:
            query['product_code'] = product_code
        if sale_type:
            query['sale_type'] = sale_type
        if start_date or end_date:
            query['sale_date'] = {}
            if start_date:
                query['sale_date']['$gte'] = start_date
            if end_date:
                query['sale_date']['$lte'] = end_date
        return db.sales_records.count_documents(query)

    @staticmethod
    def get_sales_by_period(product_code, period='month'):
        db = get_db()
        pipeline = [
            {'$match': {'product_code': product_code}},
            {'$group': {
                '_id': {
                    'year': {'$year': '$sale_date'},
                    'month': {'$month': '$sale_date'}
                },
                'total_quantity': {'$sum': '$quantity'},
                'total_amount': {'$sum': '$actual_amount'}
            }},
            {'$sort': {'_id.year': 1, '_id.month': 1}}
        ]
        return list(db.sales_records.aggregate(pipeline))

    @staticmethod
    def get_total_sales(start_date=None, end_date=None):
        db = get_db()
        query = {}
        if start_date or end_date:
            query['sale_date'] = {}
            if start_date:
                query['sale_date']['$gte'] = start_date
            if end_date:
                query['sale_date']['$lte'] = end_date
        pipeline = [
            {'$match': query},
            {'$group': {
                '_id': None,
                'total_quantity': {'$sum': '$quantity'},
                'total_amount': {'$sum': '$actual_amount'},
                'order_count': {'$sum': 1}
            }}
        ]
        result = list(db.sales_records.aggregate(pipeline))
        if result:
            return result[0]
        return {'total_quantity': 0, 'total_amount': 0, 'order_count': 0}
