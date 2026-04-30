from datetime import datetime
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class Customer:
    @staticmethod
    def create(customer_type, name, phone, email='', address='', member_level='regular', birthday=None, points=0):
        db = get_db()
        customer = {
            'customer_type': customer_type,
            'name': name,
            'phone': phone,
            'email': email,
            'address': address,
            'member_level': member_level,
            'birthday': birthday,
            'points': points,
            'total_spent': 0,
            'order_count': 0,
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'last_purchase': None
        }
        result = db.customers.insert_one(customer)
        customer['_id'] = result.inserted_id
        return serialize_doc(customer)

    @staticmethod
    def find_by_id(customer_id):
        db = get_db()
        return db.customers.find_one({'_id': customer_id})

    @staticmethod
    def find_by_phone(phone):
        db = get_db()
        return db.customers.find_one({'phone': phone})

    @staticmethod
    def find_all(skip=0, limit=50, member_level=None):
        db = get_db()
        query = {'is_active': True}
        if member_level:
            query['member_level'] = member_level
        customers = list(db.customers.find(query).skip(skip).limit(limit))
        return serialize_doc(customers)

    @staticmethod
    def count(member_level=None):
        db = get_db()
        query = {'is_active': True}
        if member_level:
            query['member_level'] = member_level
        return db.customers.count_documents(query)

    @staticmethod
    def update(customer_id, data):
        db = get_db()
        data['updated_at'] = datetime.utcnow()
        if '_id' in data:
            del data['_id']
        db.customers.update_one({'_id': customer_id}, {'$set': data})
        return Customer.find_by_id(customer_id)

    @staticmethod
    def add_points(customer_id, points):
        db = get_db()
        db.customers.update_one(
            {'_id': customer_id},
            {'$inc': {'points': points}}
        )

    @staticmethod
    def record_purchase(customer_id, amount):
        db = get_db()
        db.customers.update_one(
            {'_id': customer_id},
            {
                '$inc': {
                    'total_spent': amount,
                    'order_count': 1
                },
                '$set': {'last_purchase': datetime.utcnow()}
            }
        )
