from datetime import datetime
from bson import ObjectId
from app.utils.db import get_db
from app.utils.validators import serialize_doc
import random
import string

def generate_warehouse_code():
    return 'WH-' + ''.join(random.choices(string.digits, k=6))

class Warehouse:
    @staticmethod
    def create(name, city, address, manager_name='', manager_phone='', description='', capacity=None):
        db = get_db()

        existing_codes = list(db.warehouses.find({}, {'warehouse_code': 1}))
        existing_codes = [w.get('warehouse_code') for w in existing_codes if w.get('warehouse_code')]

        warehouse_code = generate_warehouse_code()
        while warehouse_code in existing_codes:
            warehouse_code = generate_warehouse_code()

        warehouse = {
            'warehouse_code': warehouse_code,
            'name': name,
            'city': city,
            'address': address,
            'manager_name': manager_name,
            'manager_phone': manager_phone,
            'description': description,
            'capacity': capacity,
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = db.warehouses.insert_one(warehouse)
        warehouse['_id'] = result.inserted_id
        return serialize_doc(warehouse)

    @staticmethod
    def find_by_id(warehouse_id):
        db = get_db()
        try:
            if isinstance(warehouse_id, str):
                warehouse_id = ObjectId(warehouse_id)
        except Exception:
            return None
        return db.warehouses.find_one({'_id': warehouse_id})

    @staticmethod
    def find_by_code(warehouse_code):
        db = get_db()
        return db.warehouses.find_one({'warehouse_code': warehouse_code})

    @staticmethod
    def find_all(skip=0, limit=50, city=None):
        db = get_db()
        query = {'is_active': True}
        if city:
            query['city'] = city
        warehouses = list(db.warehouses.find(query).skip(skip).limit(limit))
        return serialize_doc(warehouses)

    @staticmethod
    def count(city=None):
        db = get_db()
        query = {'is_active': True}
        if city:
            query['city'] = city
        return db.warehouses.count_documents(query)

    @staticmethod
    def get_cities():
        db = get_db()
        return db.warehouses.distinct('city', {'is_active': True})

    @staticmethod
    def update(warehouse_id, data):
        db = get_db()
        try:
            if isinstance(warehouse_id, str):
                warehouse_id = ObjectId(warehouse_id)
        except Exception:
            return None
        data['updated_at'] = datetime.utcnow()
        if '_id' in data:
            del data['_id']
        db.warehouses.update_one({'_id': warehouse_id}, {'$set': data})
        return Warehouse.find_by_id(warehouse_id)

    @staticmethod
    def delete(warehouse_id):
        db = get_db()
        try:
            if isinstance(warehouse_id, str):
                warehouse_id = ObjectId(warehouse_id)
        except Exception:
            return
        db.warehouses.update_one(
            {'_id': warehouse_id},
            {'$set': {'is_active': False, 'updated_at': datetime.utcnow()}}
        )
