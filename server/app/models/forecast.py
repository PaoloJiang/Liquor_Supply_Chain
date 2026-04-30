from datetime import datetime
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class Forecast:
    MODEL_TYPES = ['linear_regression', 'random_forest']
    TRENDS = ['up', 'down', 'stable']
    STATUSES = ['pending', 'approved', 'applied']

    @staticmethod
    def create(product_id, product_code, product_name, forecast_period,
               model_type, predicted_quantity, predicted_amount, confidence,
               historical_avg, trend, safety_stock, reorder_point,
               recommended_order_qty, feature_importance=None):
        db = get_db()
        forecast = {
            'product_id': str(product_id),
            'product_code': product_code,
            'product_name': product_name,
            'forecast_period': forecast_period,
            'model_type': model_type,
            'predicted_quantity': int(predicted_quantity),
            'predicted_amount': float(predicted_amount),
            'confidence': float(confidence),
            'historical_avg': float(historical_avg),
            'trend': trend,
            'safety_stock': int(safety_stock),
            'reorder_point': int(reorder_point),
            'recommended_order_qty': int(recommended_order_qty),
            'feature_importance': feature_importance or {},
            'status': 'pending',
            'forecast_date': datetime.utcnow(),
            'created_at': datetime.utcnow()
        }
        result = db.forecasts.insert_one(forecast)
        forecast['_id'] = result.inserted_id
        return serialize_doc(forecast)

    @staticmethod
    def find_by_id(forecast_id):
        db = get_db()
        return db.forecasts.find_one({'_id': forecast_id})

    @staticmethod
    def find_by_product(product_code, skip=0, limit=50):
        db = get_db()
        forecasts = list(
            db.forecasts.find({'product_code': product_code})
            .sort('forecast_period', -1)
            .skip(skip)
            .limit(limit)
        )
        return serialize_doc(forecasts)

    @staticmethod
    def find_all(skip=0, limit=50, status=None, product_code=None):
        db = get_db()
        query = {}
        if status:
            query['status'] = status
        if product_code:
            query['product_code'] = product_code
        forecasts = list(
            db.forecasts.find(query)
            .sort('created_at', -1)
            .skip(skip)
            .limit(limit)
        )
        return serialize_doc(forecasts)

    @staticmethod
    def count(status=None, product_code=None):
        db = get_db()
        query = {}
        if status:
            query['status'] = status
        if product_code:
            query['product_code'] = product_code
        return db.forecasts.count_documents(query)

    @staticmethod
    def get_latest_by_product(product_code):
        db = get_db()
        return db.forecasts.find_one(
            {'product_code': product_code},
            sort=[('forecast_period', -1)]
        )

    @staticmethod
    def update_status(forecast_id, status):
        db = get_db()
        db.forecasts.update_one(
            {'_id': forecast_id},
            {'$set': {'status': status, 'updated_at': datetime.utcnow()}}
        )
