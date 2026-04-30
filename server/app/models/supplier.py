from datetime import datetime
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class Supplier:
    @staticmethod
    def create(name, contact_person, phone, email, address, categories=None, bank_account='', tax_id=''):
        db = get_db()
        supplier = {
            'name': name,
            'contact_person': contact_person,
            'phone': phone,
            'email': email,
            'address': address,
            'categories': categories or [],
            'bank_account': bank_account,
            'tax_id': tax_id,
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = db.suppliers.insert_one(supplier)
        supplier['_id'] = result.inserted_id
        return serialize_doc(supplier)

    @staticmethod
    def find_by_id(supplier_id):
        db = get_db()
        return db.suppliers.find_one({'_id': supplier_id})

    @staticmethod
    def find_all(skip=0, limit=50, is_active=True):
        db = get_db()
        query = {'is_active': is_active}
        suppliers = list(db.suppliers.find(query).skip(skip).limit(limit))
        return serialize_doc(suppliers)

    @staticmethod
    def count():
        db = get_db()
        return db.suppliers.count_documents({'is_active': True})

    @staticmethod
    def update(supplier_id, data):
        db = get_db()
        data['updated_at'] = datetime.utcnow()
        if '_id' in data:
            del data['_id']
        db.suppliers.update_one({'_id': supplier_id}, {'$set': data})
        return Supplier.find_by_id(supplier_id)

    @staticmethod
    def delete(supplier_id):
        db = get_db()
        db.suppliers.update_one(
            {'_id': supplier_id},
            {'$set': {'is_active': False, 'updated_at': datetime.utcnow()}}
        )
