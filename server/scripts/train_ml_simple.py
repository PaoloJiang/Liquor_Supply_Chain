"""
Standalone ML training script - no Flask dependency
"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

import warnings
warnings.filterwarnings('ignore')

from pymongo import MongoClient
import pandas as pd
import numpy as np
from datetime import datetime, timedelta
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.preprocessing import StandardScaler
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
import joblib

# Config
MONGO_URI = "mongodb://localhost:27017/liquor_supply_chain"
MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), 'models')
os.makedirs(MODELS_DIR, exist_ok=True)

# Chinese holidays
CHINESE_HOLIDAYS = {
    'spring_festival': lambda d: (d.month == 1 and d.day >= 21) or (d.month == 2 and d.day <= 20),
    'qingming': lambda d: d.month == 4 and 4 <= d.day <= 6,
    'labor_day': lambda d: d.month == 5 and d.day == 1,
    'national_day': lambda d: d.month == 10 and 1 <= d.day <= 7,
    'mid_autumn': lambda d: (d.month == 9 and d.day >= 7) or (d.month == 10 and d.day <= 6),
    'new_year': lambda d: d.month == 1 and d.day == 1,
}

def is_chinese_holiday(date):
    for check_func in CHINESE_HOLIDAYS.values():
        if check_func(date):
            return True
    return False

def is_near_holiday(date, days=3):
    for i in range(-days, days + 1):
        if is_chinese_holiday(date + timedelta(days=i)):
            return True
    return False

def prepare_features(df):
    df['date'] = pd.to_datetime(df['date'])
    df['weekday'] = df['date'].dt.weekday
    df['month'] = df['date'].dt.month
    df['day'] = df['date'].dt.day
    df['is_weekend'] = df['weekday'].isin([5, 6]).astype(int)
    df['day_of_year'] = df['date'].dt.dayofyear
    df['week_of_year'] = df['date'].dt.isocalendar().week.astype(int)
    df['is_month_start'] = df['date'].dt.is_month_start.astype(int)
    df['is_month_end'] = df['date'].dt.is_month_end.astype(int)
    df['is_holiday'] = df['date'].apply(is_chinese_holiday).astype(int)
    df['is_holiday_near'] = df['date'].apply(is_near_holiday).astype(int)

    for lag in [1, 2, 3, 7, 14, 30]:
        df[f'lag_{lag}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].shift(lag)

    for window in [7, 14, 30]:
        df[f'rolling_mean_{window}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].transform(
            lambda x: x.rolling(window, min_periods=1).mean()
        )
        df[f'rolling_std_{window}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].transform(
            lambda x: x.rolling(window, min_periods=1).std()
        )
        if window == 7:
            df[f'rolling_min_{window}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].transform(
                lambda x: x.rolling(window, min_periods=1).min()
            )
            df[f'rolling_max_{window}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].transform(
                lambda x: x.rolling(window, min_periods=1).max()
            )

    df['trend_7'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].pct_change(7)
    df['trend_30'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].pct_change(30)

    df = df.replace([np.inf, -np.inf], 0)
    df = df.fillna(0)
    return df

FEATURE_COLS = [
    'weekday', 'month', 'day', 'day_of_year', 'week_of_year',
    'is_weekend', 'is_month_start', 'is_month_end',
    'is_holiday', 'is_holiday_near',
    'lag_1', 'lag_2', 'lag_3', 'lag_7', 'lag_14', 'lag_30',
    'rolling_mean_7', 'rolling_std_7', 'rolling_min_7', 'rolling_max_7',
    'rolling_mean_14', 'rolling_std_14',
    'rolling_mean_30', 'rolling_std_30',
    'trend_7', 'trend_30'
]

def main():
    print("=" * 60)
    print("ML Model Training with Real Data")
    print("=" * 60)

    client = MongoClient(MONGO_URI)
    db = client.liquor_supply_chain

    print(f"Sales records in DB: {db.sales_records.count_documents({})}")
    print(f"Products in DB: {db.products.count_documents({})}")

    # Aggregation pipeline
    pipeline = [
        {'$match': {'warehouse_id': 'WH-001'}},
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

    print("Running aggregation pipeline...")
    agg_result = list(db.sales_records.aggregate(pipeline))
    print(f"Aggregation returned {len(agg_result)} records")

    # Convert to DataFrame
    records = []
    for item in agg_result:
        records.append({
            'date': item['_id']['date'],
            'product_code': item['_id']['product_code'],
            'warehouse_id': item['_id']['warehouse_id'],
            'quantity': abs(item['total_quantity']),
            'amount': item['total_amount']
        })
    df = pd.DataFrame(records)
    print(f"DataFrame shape: {df.shape}")

    if len(df) < 10:
        print("Error: Insufficient data")
        return

    df = prepare_features(df)
    X = df[FEATURE_COLS].values
    y = df['quantity'].values

    scaler = StandardScaler()
    X_scaled = scaler.fit_transform(X)

    models = {
        'rf': RandomForestRegressor(n_estimators=100, max_depth=10, random_state=42, n_jobs=-1),
        'gb': GradientBoostingRegressor(n_estimators=100, max_depth=5, random_state=42)
    }

    metrics = {'trained_at': datetime.utcnow().isoformat(), 'samples': len(df), 'feature_count': len(FEATURE_COLS)}

    print("\nTraining models...")
    for model_name, model in models.items():
        print(f"  Training {model_name}...")
        model.fit(X_scaled, y)
        y_pred = model.predict(X_scaled)
        mae = mean_absolute_error(y, y_pred)
        rmse = np.sqrt(mean_squared_error(y, y_pred))
        r2 = r2_score(y, y_pred)
        mape = np.mean(np.abs((y - y_pred) / (y + 1e-10))) * 100

        metrics[model_name] = {'mae': float(mae), 'rmse': float(rmse), 'r2': float(r2), 'mape': float(mape)}

        # Save model
        joblib.dump(model, os.path.join(MODELS_DIR, f'sales_forecast_model_{model_name}.pkl'))
        print(f"    MAE: {mae:.4f}, RMSE: {rmse:.4f}, R2: {r2:.4f}")

    # Save scaler
    joblib.dump(scaler, os.path.join(MODELS_DIR, 'scaler.pkl'))
    joblib.dump(metrics, os.path.join(MODELS_DIR, 'metrics.pkl'))

    print("\n" + "=" * 60)
    print("Training Completed!")
    print("=" * 60)
    print(f"Samples: {metrics['samples']}")
    print(f"Feature count: {metrics['feature_count']}")
    print("\nModel Metrics:")
    for model_name in ['rf', 'gb']:
        m = metrics[model_name]
        print(f"  {model_name}: MAE={m['mae']:.4f}, R2={m['r2']:.4f}")
    print("\n[OK] Models saved to", MODELS_DIR)

if __name__ == '__main__':
    main()