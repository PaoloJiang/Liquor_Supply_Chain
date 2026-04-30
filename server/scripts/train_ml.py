"""
Train ML models using the imported sales data
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from flask import Flask
from app.config import Config
from app.utils.db import init_db
from app.services.ml_service import MLService
from pymongo import MongoClient
import warnings
warnings.filterwarnings('ignore')

def main():
    print("=" * 60)
    print("ML Model Training with Real Data")
    print("=" * 60)

    app = Flask(__name__)
    app.config.from_object(Config)
    init_db(app)

    client = MongoClient('mongodb://localhost:27017/liquor_supply_chain')
    db = client.liquor_supply_chain

    print(f"Sales records in DB: {db.sales_records.count_documents({})}")
    print(f"Products in DB: {db.products.count_documents({})}")

    unique_prods = db.sales_records.distinct('product_code')
    print(f"Unique products in sales: {len(unique_prods)}")

    unique_dates = db.sales_records.distinct('sale_date')
    print(f"Unique dates: {len(unique_dates)}")

    # Override get_sales_data to use all historical data (no date filter)
    def get_sales_data_all(cls, warehouse_id=None, product_code=None, start_date=None, end_date=None):
        db_local = client.liquor_supply_chain
        match_conditions = {}
        if warehouse_id:
            match_conditions['warehouse_id'] = warehouse_id
        if product_code:
            match_conditions['product_code'] = product_code

        pipeline = [
            {'$match': match_conditions},
            {'$group': {
                '_id': {
                    'date': {'$dateToString': {'format': '%Y-%m-%d', 'date': '$sale_date'}},
                    'product_code': '$product_code',
                    'warehouse_id': '$warehouse_id'
                },
                'total_quantity': {'$sum': '$quantity'},
                'total_amount': {'$sum': '$actual_amount'}
            }},
            {'$sort': {'_id.date': 1}}
        ]

        result = list(db_local.sales_records.aggregate(pipeline))
        print(f"  Aggregation returned {len(result)} records")
        return result

    MLService.get_sales_data = classmethod(get_sales_data_all).__get__(None, MLService)

    print("\nStarting model training (rf, gb only)...")
    print("-" * 60)

    result = MLService.train(
        warehouse_id='WH-001',
        models_to_train=['rf', 'gb'],
        auto_tune=False
    )

    if 'error' in result:
        print(f"Error: {result['error']}")
    else:
        print("\n" + "=" * 60)
        print("Training Completed!")
        print("=" * 60)
        print(f"Trained at: {result.get('trained_at', 'N/A')}")
        print(f"Samples: {result.get('samples', 'N/A')}")
        print(f"Feature count: {result.get('feature_count', 'N/A')}")
        print("\nModel Metrics:")
        for model_name in ['rf', 'gb']:
            if model_name in result and isinstance(result[model_name], dict):
                metrics = result[model_name]
                print(f"  {model_name}:")
                print(f"    MAE: {metrics.get('mae', 'N/A'):.4f}")
                print(f"    RMSE: {metrics.get('rmse', 'N/A'):.4f}")
                print(f"    R2: {metrics.get('r2', 'N/A'):.4f}")
                print(f"    MAPE: {metrics.get('mape', 'N/A'):.2f}%")
        print("\n[OK] Models trained and saved successfully!")

if __name__ == '__main__':
    main()