from datetime import datetime
from bson import ObjectId
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class Product:
    @staticmethod
    def create(product_code, name, category, brand, origin, alcohol_content,
               specification, unit_price, cost_price, supplier, description='',
               image_url='', name_en='',):
        db = get_db()
        product = {
            'product_code': product_code,
            'name': name,
            'name_en': name_en,
            'category': category,
            'brand': brand,
            'origin': origin,
            'alcohol_content': alcohol_content,
            'specification': specification,
            'unit_price': float(unit_price),
            'cost_price': float(cost_price),
            'supplier': supplier,
            'description': description,
            'image_url': image_url,
            'is_active': True,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = db.products.insert_one(product)
        product['_id'] = result.inserted_id
        return serialize_doc(product)

    @staticmethod
    def find_by_id(product_id):
        db = get_db()
        try:
            if isinstance(product_id, str):
                return db.products.find_one({'_id': ObjectId(product_id)})
            return db.products.find_one({'_id': product_id})
        except Exception:
            return None

    @staticmethod
    def find_by_code(product_code):
        db = get_db()
        return db.products.find_one({'product_code': product_code})

    @staticmethod
    def find_all(skip=0, limit=50, category=None):
        db = get_db()
        query = {'is_active': True}
        if category:
            query['category'] = category
        products = list(db.products.find(query).skip(skip).limit(limit))
        return serialize_doc(products)

    @staticmethod
    def count(category=None):
        db = get_db()
        query = {'is_active': True}
        if category:
            query['category'] = category
        return db.products.count_documents(query)

    @staticmethod
    def get_categories():
        db = get_db()
        categories = db.products.distinct('category', {'is_active': True})
        return categories

    @staticmethod
    def update(product_id, data):
        db = get_db()
        try:
            if isinstance(product_id, str):
                product_id = ObjectId(product_id)
        except Exception:
            return None
        data['updated_at'] = datetime.utcnow()
        if '_id' in data:
            del data['_id']
        db.products.update_one({'_id': product_id}, {'$set': data})
        return Product.find_by_id(product_id)

    @staticmethod
    def delete(product_id):
        db = get_db()
        try:
            if isinstance(product_id, str):
                product_id = ObjectId(product_id)
        except Exception:
            return
        db.products.update_one(
            {'_id': product_id},
            {'$set': {'is_active': False, 'updated_at': datetime.utcnow()}}
        )
