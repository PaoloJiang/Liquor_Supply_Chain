import os
import pickle
import joblib
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from sklearn.linear_model import LinearRegression, Ridge, Lasso
from sklearn.ensemble import RandomForestRegressor, GradientBoostingRegressor
from sklearn.svm import SVR
from sklearn.neighbors import KNeighborsRegressor
from sklearn.preprocessing import StandardScaler, MinMaxScaler
from sklearn.model_selection import TimeSeriesSplit
from sklearn.metrics import mean_absolute_error, mean_squared_error, r2_score
from app.utils.db import get_db

# 中国法定节假日（每年需更新，这里使用通用规则）
CHINESE_HOLIDAYS = {
    # 春节 (农历正月初一，一般在1月21日-2月20日之间)
    'spring_festival': lambda d: (d.month == 1 and d.day >= 21) or (d.month == 2 and d.day <= 20),
    # 清明节 (4月4-6日)
    'qingming': lambda d: d.month == 4 and 4 <= d.day <= 6,
    # 劳动节 (5月1日)
    'labor_day': lambda d: d.month == 5 and d.day == 1,
    # 国庆节 (10月1-7日)
    'national_day': lambda d: d.month == 10 and 1 <= d.day <= 7,
    # 中秋节 (农历八月十五，一般在9月7日-10月6日)
    'mid_autumn': lambda d: (d.month == 9 and d.day >= 7) or (d.month == 10 and d.day <= 6),
    # 元旦 (1月1日)
    'new_year': lambda d: d.month == 1 and d.day == 1,
}

MODELS_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.dirname(__file__))), 'models')
os.makedirs(MODELS_DIR, exist_ok=True)

class MLService:
    _models_loaded = False
    _models = {}
    _scaler = None
    _last_train_date = None
    _metrics = None

    # 模型默认参数
    DEFAULT_N_ESTIMATORS = 100
    DEFAULT_MAX_DEPTH_RF = 10
    DEFAULT_MAX_DEPTH_GB = 5
    DEFAULT_LEARNING_RATE = 0.1
    DEFAULT_K_NEIGHBORS = 5
    
    AVAILABLE_MODELS = {
        'linear': '线性回归',
        'ridge': '岭回归',
        'rf': '随机森林',
        'gb': '梯度提升',
        'svr': '支持向量回归',
        'knn': 'K近邻回归'
    }

    # 超参数搜索空间
    PARAM_GRIDS = {
        'rf': {
            'n_estimators': [50, 100, 200, 300],
            'max_depth': [5, 10, 15, 20, None],
            'min_samples_split': [2, 5, 10],
            'min_samples_leaf': [1, 2, 4],
            'max_features': ['sqrt', 'log2', None]
        },
        'gb': {
            'n_estimators': [50, 100, 200],
            'max_depth': [3, 5, 7, 10],
            'learning_rate': [0.01, 0.05, 0.1, 0.2],
            'subsample': [0.7, 0.8, 0.9, 1.0],
            'min_samples_split': [2, 5, 10]
        },
        'ridge': {
            'alpha': [0.001, 0.01, 0.1, 1.0, 10.0, 100.0]
        },
        'svr': {
            'C': [0.1, 1, 10, 100],
            'epsilon': [0.01, 0.1, 0.2],
            'kernel': ['rbf', 'linear']
        },
        'knn': {
            'n_neighbors': [3, 5, 7, 9, 11],
            'weights': ['uniform', 'distance'],
            'p': [1, 2]
        }
    }

    # 增强特征列
    ENHANCED_FEATURE_COLS = [
        # 时间特征
        'weekday', 'month', 'day', 'day_of_year', 'week_of_year',
        'is_weekend', 'is_month_start', 'is_month_end',
        # 节假日
        'is_holiday', 'is_holiday_near',
        # 滞后特征
        'lag_1', 'lag_2', 'lag_3', 'lag_7', 'lag_14', 'lag_30',
        # 滚动特征
        'rolling_mean_7', 'rolling_std_7', 'rolling_min_7', 'rolling_max_7',
        'rolling_mean_14', 'rolling_std_14',
        'rolling_mean_30', 'rolling_std_30',
        # 趋势特征
        'trend_7', 'trend_30'
    ]

    @classmethod
    def _ensure_models_dir(cls):
        os.makedirs(MODELS_DIR, exist_ok=True)

    @classmethod
    def _is_chinese_holiday(cls, date):
        """判断是否为中国法定节假日"""
        for holiday_name, check_func in CHINESE_HOLIDAYS.items():
            if check_func(date):
                return True
        return False

    @classmethod
    def _is_near_holiday(cls, date, days=3):
        """判断是否临近节假日"""
        for i in range(-days, days + 1):
            if cls._is_chinese_holiday(date + timedelta(days=i)):
                return True
        return False

    @classmethod
    def load_models(cls):
        if cls._models_loaded and cls._models:
            return True

        cls._ensure_models_dir()

        model_path = os.path.join(MODELS_DIR, 'sales_forecast_model.pkl')
        scaler_path = os.path.join(MODELS_DIR, 'scaler.pkl')
        metrics_path = os.path.join(MODELS_DIR, 'metrics.pkl')

        try:
            for model_name in cls.AVAILABLE_MODELS.keys():
                model_file = model_path.replace('.pkl', f'_{model_name}.pkl')
                if os.path.exists(model_file):
                    cls._models[model_name] = joblib.load(model_file)
            
            if os.path.exists(scaler_path):
                cls._scaler = joblib.load(scaler_path)
            if os.path.exists(metrics_path):
                cls._metrics = joblib.load(metrics_path)
                
            cls._models_loaded = True
            print(f'Models loaded successfully from {MODELS_DIR}: {list(cls._models.keys())}')
            return True
        except Exception as e:
            print(f'Failed to load models: {e}')

        cls._models_loaded = True
        cls._models = {}
        cls._metrics = None
        return False

    @classmethod
    def save_models(cls):
        cls._ensure_models_dir()

        model_path = os.path.join(MODELS_DIR, 'sales_forecast_model.pkl')
        scaler_path = os.path.join(MODELS_DIR, 'scaler.pkl')
        metrics_path = os.path.join(MODELS_DIR, 'metrics.pkl')

        try:
            for model_name, model in cls._models.items():
                model_file = model_path.replace('.pkl', f'_{model_name}.pkl')
                joblib.dump(model, model_file)
            
            if cls._scaler:
                joblib.dump(cls._scaler, scaler_path)
            if cls._metrics:
                joblib.dump(cls._metrics, metrics_path)
            print(f'Models saved successfully to {MODELS_DIR}: {list(cls._models.keys())}')
            return True
        except Exception as e:
            print(f'Failed to save models: {e}')
            return False

    @classmethod
    def get_sales_data(cls, warehouse_id=None, product_code=None, start_date=None, end_date=None):
        from pymongo import MongoClient
        from app.config import Config

        client = MongoClient(Config.MONGO_URI)
        db = client.get_database()

        # 使用 sales_records 集合获取销售数据
        match_conditions = {}
        if warehouse_id:
            match_conditions['warehouse_id'] = warehouse_id
        if product_code:
            match_conditions['product_code'] = product_code
        if start_date:
            match_conditions['sale_date'] = {'$gte': start_date}
        if end_date:
            if 'sale_date' in match_conditions:
                match_conditions['sale_date']['$lte'] = end_date
            else:
                match_conditions['sale_date'] = {'$lte': end_date}

        # When no specific product, limit to top products by sales volume
        if not product_code:
            top_pipeline = [
                {'$match': match_conditions},
                {'$group': {
                    '_id': '$product_code',
                    'total_qty': {'$sum': '$quantity'}
                }},
                {'$sort': {'total_qty': -1}},
                {'$limit': 100}
            ]
            top_products = [r['_id'] for r in db.sales_records.aggregate(top_pipeline)]
            if top_products:
                match_conditions['product_code'] = {'$in': top_products}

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

        result = list(db.sales_records.aggregate(pipeline))
        client.close()
        return result

    @classmethod
    def prepare_features(cls, df):
        df['date'] = pd.to_datetime(df['date'])

        # 基础时间特征
        df['weekday'] = df['date'].dt.weekday
        df['month'] = df['date'].dt.month
        df['day'] = df['date'].dt.day
        df['is_weekend'] = df['weekday'].isin([5, 6]).astype(int)

        # 增强时间特征
        df['day_of_year'] = df['date'].dt.dayofyear
        df['week_of_year'] = df['date'].dt.isocalendar().week.astype(int)
        df['is_month_start'] = df['date'].dt.is_month_start.astype(int)
        df['is_month_end'] = df['date'].dt.is_month_end.astype(int)

        # 节假日特征
        df['is_holiday'] = df['date'].apply(cls._is_chinese_holiday).astype(int)
        df['is_holiday_near'] = df['date'].apply(cls._is_near_holiday).astype(int)

        # 多级滞后特征
        for lag in [1, 2, 3, 7, 14, 30]:
            df[f'lag_{lag}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].shift(lag)

        # 滚动统计特征 (多个窗口)
        for window in [7, 14, 30]:
            df[f'rolling_mean_{window}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].transform(
                lambda x: x.rolling(window, min_periods=1).mean()
            )
            df[f'rolling_std_{window}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].transform(
                lambda x: x.rolling(window, min_periods=1).std()
            )
            if window == 7:  # 只为最小窗口添加 min/max
                df[f'rolling_min_{window}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].transform(
                    lambda x: x.rolling(window, min_periods=1).min()
                )
                df[f'rolling_max_{window}'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].transform(
                    lambda x: x.rolling(window, min_periods=1).max()
                )

        # 趋势特征
        df['trend_7'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].pct_change(7)
        df['trend_30'] = df.groupby(['product_code', 'warehouse_id'])['quantity'].pct_change(30)

        # 替换无穷值和填充NaN
        df = df.replace([np.inf, -np.inf], 0)
        df = df.fillna(0)

        return df

    @classmethod
    def _prepare_dataframe(cls, sales_data):
        """将销售数据转换为DataFrame"""
        records = []
        for item in sales_data:
            records.append({
                'date': item['_id']['date'],
                'product_code': item['_id']['product_code'],
                'warehouse_id': item['_id']['warehouse_id'],
                'quantity': abs(item['total_quantity']),
                'amount': item['total_amount']
            })
        return pd.DataFrame(records)

    @classmethod
    def train(cls, warehouse_id=None, product_code=None, models_to_train=None, auto_tune=False, tune_iter=20):
        if models_to_train is None:
            models_to_train = ['linear', 'ridge', 'rf', 'gb', 'svr', 'knn']

        # Use all historical data (no date filter)
        sales_data = cls.get_sales_data(
            warehouse_id=warehouse_id,
            product_code=product_code
        )

        if not sales_data or len(sales_data) < 10:
            return {'error': 'Insufficient sales data for training. Need at least 10 records.'}

        df = cls._prepare_dataframe(sales_data)
        df = cls.prepare_features(df)

        # 使用增强特征列
        feature_cols = cls.ENHANCED_FEATURE_COLS
        X = df[feature_cols].values
        y = df['quantity'].values

        cls._scaler = StandardScaler()
        X_scaled = cls._scaler.fit_transform(X)

        cls._models = {}
        cls._metrics = {'trained_at': datetime.utcnow().isoformat(), 'samples': len(df), 'feature_count': len(feature_cols)}

        # 时序交叉验证
        tscv = TimeSeriesSplit(n_splits=5)
        cv_results = {}

        # 首先进行交叉验证评估
        for model_name in models_to_train:
            model = cls._get_model_instance(model_name)
            if model is None:
                continue

            fold_scores = []
            for train_idx, val_idx in tscv.split(X_scaled):
                X_train, X_val = X_scaled[train_idx], X_scaled[val_idx]
                y_train, y_val = y[train_idx], y[val_idx]

                model_clone = cls._get_model_instance(model_name)
                model_clone.fit(X_train, y_train)
                y_pred = model_clone.predict(X_val)
                mae = mean_absolute_error(y_val, y_pred)
                fold_scores.append(mae)

            cv_results[model_name] = {
                'cv_mae_mean': float(np.mean(fold_scores)),
                'cv_mae_std': float(np.std(fold_scores)),
                'fold_scores': [float(s) for s in fold_scores]
            }

        # 根据CV结果自动选择最佳模型参数（如果开启自动调优）
        best_params = {}
        if auto_tune and tune_iter > 0:
            for model_name in models_to_train:
                if model_name in cls.PARAM_GRIDS:
                    tune_result = cls.tune_hyperparameters(
                        warehouse_id=warehouse_id,
                        product_code=product_code,
                        model_type=model_name,
                        cv_folds=3
                    )
                    if 'error' not in tune_result:
                        best_params[model_name] = tune_result.get('best_params', {})

        # 训练最终模型
        for model_name in models_to_train:
            model = cls._get_model_instance(model_name, custom_params=best_params.get(model_name))
            if model is None:
                continue
            model.fit(X_scaled, y)
            cls._models[model_name] = model

            y_pred = model.predict(X_scaled)
            cls._metrics[model_name] = {
                'mae': float(mean_absolute_error(y, y_pred)),
                'rmse': float(np.sqrt(mean_squared_error(y, y_pred))),
                'r2': float(r2_score(y, y_pred)),
                'mape': float(np.mean(np.abs((y - y_pred) / (y + 1e-10))) * 100),
                'cv_mae': cv_results[model_name]['cv_mae_mean'],
                'cv_mae_std': cv_results[model_name]['cv_mae_std']
            }

        cls._last_train_date = datetime.utcnow()
        cls.save_models()

        return cls._metrics

    @classmethod
    def _get_model_instance(cls, model_type, custom_params=None):
        """获取模型实例"""
        params = custom_params or {}

        if model_type == 'linear':
            return LinearRegression()
        elif model_type == 'ridge':
            return Ridge(alpha=params.get('alpha', 1.0), random_state=42)
        elif model_type == 'rf':
            return RandomForestRegressor(
                n_estimators=params.get('n_estimators', cls.DEFAULT_N_ESTIMATORS),
                max_depth=params.get('max_depth', cls.DEFAULT_MAX_DEPTH_RF),
                min_samples_split=params.get('min_samples_split', 2),
                min_samples_leaf=params.get('min_samples_leaf', 1),
                max_features=params.get('max_features', 'sqrt'),
                random_state=42, n_jobs=-1
            )
        elif model_type == 'gb':
            return GradientBoostingRegressor(
                n_estimators=params.get('n_estimators', cls.DEFAULT_N_ESTIMATORS),
                max_depth=params.get('max_depth', cls.DEFAULT_MAX_DEPTH_GB),
                learning_rate=params.get('learning_rate', cls.DEFAULT_LEARNING_RATE),
                subsample=params.get('subsample', 1.0),
                min_samples_split=params.get('min_samples_split', 2),
                random_state=42
            )
        elif model_type == 'svr':
            return SVR(
                C=params.get('C', 1.0),
                epsilon=params.get('epsilon', 0.1),
                kernel=params.get('kernel', 'rbf')
            )
        elif model_type == 'knn':
            return KNeighborsRegressor(
                n_neighbors=params.get('n_neighbors', cls.DEFAULT_K_NEIGHBORS),
                weights=params.get('weights', 'distance'),
                p=params.get('p', 2)
            )
        return None

    @classmethod
    def tune_hyperparameters(cls, warehouse_id=None, product_code=None, model_type='rf', cv_folds=5):
        """超参数调优"""
        from sklearn.model_selection import RandomizedSearchCV
        import warnings
        warnings.filterwarnings('ignore')

        sales_data = cls.get_sales_data(
            warehouse_id=warehouse_id,
            product_code=product_code,
            start_date=datetime.utcnow() - timedelta(days=365)
        )

        if not sales_data or len(sales_data) < 10:
            return {'error': 'Insufficient sales data for tuning. Need at least 10 records.'}

        df = cls._prepare_dataframe(sales_data)
        df = cls.prepare_features(df)

        feature_cols = cls.ENHANCED_FEATURE_COLS
        X = df[feature_cols].values
        y = df['quantity'].values

        scaler = StandardScaler()
        X_scaled = scaler.fit_transform(X)

        tscv = TimeSeriesSplit(n_splits=cv_folds)

        base_model = cls._get_model_instance(model_type)
        if base_model is None:
            return {'error': f'Unknown model type: {model_type}'}

        param_grid = cls.PARAM_GRIDS.get(model_type, {})
        if not param_grid:
            return {'error': f'No param grid for model type: {model_type}'}

        search = RandomizedSearchCV(
            base_model,
            param_grid,
            n_iter=min(20, 30),
            cv=tscv,
            scoring='neg_mean_absolute_error',
            random_state=42,
            n_jobs=-1
        )

        search.fit(X_scaled, y)

        return {
            'best_params': search.best_params_,
            'best_score': float(-search.best_score_),
            'model_type': model_type
        }

    @classmethod
    def forecast(cls, warehouse_id, product_code, horizon_days=7, model_type=None):
        if not cls._models_loaded:
            cls.load_models()

        # 自动选择最佳模型
        if model_type is None:
            model_type = cls.get_best_model_for_prediction(warehouse_id, product_code)

        if not cls._models or model_type not in cls._models:
            return {'error': f'Model {model_type} not trained. Please train the model first.'}

        db = get_db()
        product = db.products.find_one({'product_code': product_code})
        if not product:
            return {'error': f'Product not found: {product_code}'}

        # 获取历史数据用于计算滞后特征
        historical_sales = list(db.sales_records.find({
            'product_code': product_code,
            'warehouse_id': warehouse_id
        }).sort('sale_date', -1).limit(60))

        today = datetime.utcnow()
        forecasts = []

        for i in range(horizon_days):
            forecast_date = today + timedelta(days=i+1)
            weekday = forecast_date.weekday()
            is_weekend = 1 if weekday in [5, 6] else 0

            # 计算滞后特征
            lag_1 = abs(historical_sales[0]['quantity']) if len(historical_sales) > 0 else 0
            lag_2 = abs(historical_sales[1]['quantity']) if len(historical_sales) > 1 else 0
            lag_3 = abs(historical_sales[2]['quantity']) if len(historical_sales) > 2 else 0
            lag_7 = abs(historical_sales[6]['quantity']) if len(historical_sales) > 6 else 0
            lag_14 = abs(historical_sales[13]['quantity']) if len(historical_sales) > 13 else 0
            lag_30 = abs(historical_sales[29]['quantity']) if len(historical_sales) > 29 else 0

            # 计算滚动特征
            recent_quantities = [abs(s['quantity']) for s in historical_sales[:30]]
            rolling_mean_7 = np.mean(recent_quantities[:7]) if len(recent_quantities) >= 7 else np.mean(recent_quantities) if recent_quantities else 0
            rolling_std_7 = np.std(recent_quantities[:7]) if len(recent_quantities) >= 7 else 0
            rolling_min_7 = np.min(recent_quantities[:7]) if len(recent_quantities) >= 7 else np.min(recent_quantities) if recent_quantities else 0
            rolling_max_7 = np.max(recent_quantities[:7]) if len(recent_quantities) >= 7 else np.max(recent_quantities) if recent_quantities else 0
            rolling_mean_14 = np.mean(recent_quantities[:14]) if len(recent_quantities) >= 14 else np.mean(recent_quantities) if recent_quantities else 0
            rolling_std_14 = np.std(recent_quantities[:14]) if len(recent_quantities) >= 14 else 0
            rolling_mean_30 = np.mean(recent_quantities) if recent_quantities else 0
            rolling_std_30 = np.std(recent_quantities) if len(recent_quantities) > 1 else 0

            # 计算趋势
            trend_7 = (lag_1 - lag_7) / (lag_7 + 1e-6) if lag_7 > 0 else 0
            trend_30 = (lag_1 - lag_30) / (lag_30 + 1e-6) if lag_30 > 0 else 0

            # Convert to pandas Timestamp for is_month_start/is_month_end
            forecast_ts = pd.Timestamp(forecast_date)
            is_month_start = 1 if forecast_ts.is_month_start else 0
            is_month_end = 1 if forecast_ts.is_month_end else 0

            # 构建增强特征向量
            features = np.array([[
                weekday, forecast_date.month, forecast_date.day, forecast_date.timetuple().tm_yday, (forecast_date.isocalendar()[1]),
                is_weekend, is_month_start, is_month_end,
                cls._is_chinese_holiday(forecast_date), cls._is_near_holiday(forecast_date),
                lag_1, lag_2, lag_3, lag_7, lag_14, lag_30,
                rolling_mean_7, rolling_std_7, rolling_min_7, rolling_max_7,
                rolling_mean_14, rolling_std_14,
                rolling_mean_30, rolling_std_30,
                trend_7, trend_30
            ]])

            features_scaled = cls._scaler.transform(features)

            model = cls._models[model_type]
            predicted = model.predict(features_scaled)[0]
            predicted = max(0, predicted)

            forecasts.append({
                'date': forecast_date.strftime('%Y-%m-%d'),
                'day_of_week': ['周一', '周二', '周三', '周四', '周五', '周六', '周日'][weekday],
                'predicted_quantity': round(predicted, 2),
                'warehouse_id': warehouse_id,
                'product_code': product_code,
                'product_name': product.get('name', ''),
                'model_used': model_type
            })

        return {'forecasts': forecasts, 'horizon_days': horizon_days, 'model_type': model_type}

    @classmethod
    def forecast_all_models(cls, warehouse_id, product_code, horizon_days=7):
        if not cls._models_loaded:
            cls.load_models()

        if not cls._models:
            return {'error': 'No models trained. Please train the models first.'}

        forecasts_by_model = {}
        for model_name in cls._models.keys():
            result = cls.forecast(warehouse_id, product_code, horizon_days, model_name)
            if 'error' not in result:
                forecasts_by_model[model_name] = result['forecasts']

        ensemble_forecasts = cls._create_ensemble_forecast(forecasts_by_model, horizon_days)

        return {
            'forecasts_by_model': forecasts_by_model,
            'ensemble': ensemble_forecasts,
            'horizon_days': horizon_days,
            'models_available': list(cls._models.keys())
        }

    @classmethod
    def _create_ensemble_forecast(cls, forecasts_by_model, horizon_days):
        if not forecasts_by_model:
            return []

        ensemble = []
        model_names = list(forecasts_by_model.keys())
        
        for i in range(horizon_days):
            quantities = []
            for model_name in model_names:
                if i < len(forecasts_by_model[model_name]):
                    quantities.append(forecasts_by_model[model_name][i]['predicted_quantity'])
            
            if quantities:
                avg_quantity = np.mean(quantities)
                median_quantity = np.median(quantities)
                
                ensemble.append({
                    'date': forecasts_by_model[model_names[0]][i]['date'],
                    'day_of_week': forecasts_by_model[model_names[0]][i]['day_of_week'],
                    'predicted_quantity': round(avg_quantity, 2),
                    'median_quantity': round(median_quantity, 2),
                    'min_quantity': round(min(quantities), 2),
                    'max_quantity': round(max(quantities), 2),
                    'model_count': len(quantities)
                })
        
        return ensemble

    @classmethod
    def get_metrics(cls):
        models_loaded = cls.load_models()
        if not models_loaded or cls._metrics is None:
            return {'error': 'No metrics available. Please train the model first.'}
        return cls._metrics

    @classmethod
    def get_available_models(cls):
        return {
            name: {
                'name': name,
                'display_name': cls.AVAILABLE_MODELS.get(name, name),
                'is_trained': name in cls._models
            }
            for name in cls.AVAILABLE_MODELS.keys()
        }

    @classmethod
    def compare_models(cls):
        if not cls._metrics or 'trained_at' not in cls._metrics:
            return {'error': 'No models trained. Please train the models first.'}

        comparison = {}
        for model_name, metrics in cls._metrics.items():
            # Skip metadata fields (trained_at, samples, feature_count) and non-dict metrics
            if model_name in ['trained_at', 'samples', 'feature_count']:
                continue
            if not isinstance(metrics, dict):
                continue

            comparison[model_name] = {
                'display_name': cls.AVAILABLE_MODELS.get(model_name, model_name),
                'mae': metrics.get('mae', 0),
                'rmse': metrics.get('rmse', 0),
                'r2': metrics.get('r2', 0),
                'mape': metrics.get('mape', 0),
                'score': (1 / (1 + metrics.get('mae', 1))) * metrics.get('r2', 0)
            }

        sorted_models = sorted(comparison.items(), key=lambda x: x[1]['score'], reverse=True)
        
        return {
            'comparison': dict(sorted_models),
            'best_model': sorted_models[0][0] if sorted_models else None,
            'trained_at': cls._metrics.get('trained_at'),
            'samples': cls._metrics.get('samples')
        }

    @classmethod
    def get_replenishment_suggestions(cls, warehouse_id=None, lead_time_days=7, safety_stock_days=3, model_type='rf'):
        if not cls._models_loaded:
            cls.load_models()

        if not cls._models or model_type not in cls._models:
            if not cls._models:
                return {'error': 'No models trained. Please train the models first.'}
            model_type = list(cls._models.keys())[0]

        db = get_db()
        query = {}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id

        inventory_items = list(db.inventory.find(query).limit(100))

        # 批量获取产品以避免 N+1 查询
        product_ids = [item.get('product_id') for item in inventory_items if item.get('product_id')]
        products = list(db.products.find({'_id': {'$in': product_ids}}))
        product_map = {str(p['_id']): p for p in products}

        suggestions = []
        for item in inventory_items:
            product = product_map.get(str(item.get('product_id')))
            if not product:
                continue

            forecast_result = cls.forecast(
                warehouse_id=item['warehouse_id'],
                product_code=item['product_code'],
                horizon_days=lead_time_days,
                model_type=model_type
            )

            if 'error' in forecast_result:
                continue

            forecasts = forecast_result.get('forecasts', [])
            avg_daily_usage = np.mean([f['predicted_quantity'] for f in forecasts]) if forecasts else 0

            lead_time = product.get('default_lead_time_days', lead_time_days)
            safety_stock = item.get('safety_stock', avg_daily_usage * safety_stock_days)

            reorder_point = (avg_daily_usage * lead_time) + safety_stock
            current_stock = item.get('current_stock', 0)
            in_transit = item.get('in_transit_stock', 0)
            available = current_stock + in_transit

            if available < reorder_point:
                recommended_order = max(0, round(reorder_point - available + (avg_daily_usage * 7)))
                suggestions.append({
                    'warehouse_id': item['warehouse_id'],
                    'product_code': item['product_code'],
                    'product_name': product.get('name', ''),
                    'category': product.get('category', ''),
                    'current_stock': current_stock,
                    'in_transit_stock': in_transit,
                    'available_stock': available,
                    'safety_stock': round(safety_stock, 2),
                    'reorder_point': round(reorder_point, 2),
                    'avg_daily_usage': round(avg_daily_usage, 2),
                    'recommended_order_qty': recommended_order,
                    'urgency': 'high' if current_stock < safety_stock else 'normal'
                })

        suggestions.sort(key=lambda x: x['urgency'] == 'high', reverse=True)
        return {'suggestions': suggestions}

    @classmethod
    def recommend_best_model(cls, warehouse_id=None, product_code=None):
        """推荐最佳模型"""
        if not cls._models or not cls._metrics:
            return {'error': 'No models trained. Please train models first.'}

        model_scores = {}

        # Get all model metrics (excluding metadata fields)
        model_metrics = {k: v for k, v in cls._metrics.items()
                        if k not in ['trained_at', 'samples', 'feature_count'] and isinstance(v, dict)}

        all_maes = [m.get('mae', float('inf')) for m in model_metrics.values() if isinstance(m, dict) and 'mae' in m]
        avg_mae = np.mean(all_maes) if all_maes else float('inf')

        for model_name, metrics in model_metrics.items():
            mae = metrics.get('mae', float('inf'))
            rmse = metrics.get('rmse', float('inf'))
            r2 = metrics.get('r2', 0)
            cv_mae = metrics.get('cv_mae', mae)

            # 综合得分 (越低越好)
            score = (0.4 * mae + 0.2 * rmse + 0.3 * cv_mae - 0.1 * r2) / (mae + 1)

            reasons = []
            if mae < avg_mae:
                reasons.append('MAE表现优异')
            if cv_mae < mae * 1.2:
                reasons.append('交叉验证稳定')
            if r2 > 0.7:
                reasons.append('R²解释力强')

            model_scores[model_name] = {
                'score': float(score),
                'mae': float(mae),
                'rmse': float(rmse),
                'r2': float(r2),
                'cv_mae': float(cv_mae),
                'reasons': reasons
            }

        sorted_models = sorted(model_scores.items(), key=lambda x: x[1]['score'])
        best_model = sorted_models[0]

        return {
            'recommended_model': best_model[0],
            'display_name': cls.AVAILABLE_MODELS.get(best_model[0], best_model[0]),
            'all_models_ranking': [
                {
                    'rank': i + 1,
                    'model': name,
                    'display_name': cls.AVAILABLE_MODELS.get(name, name),
                    'score': data['score'],
                    'reasons': data['reasons']
                }
                for i, (name, data) in enumerate(sorted_models)
            ]
        }

    @classmethod
    def get_best_model_for_prediction(cls, warehouse_id=None, product_code=None):
        """获取用于预测的最佳模型"""
        # 尝试加载已保存的推荐模型
        best_model_path = os.path.join(MODELS_DIR, 'best_model.txt')
        if os.path.exists(best_model_path):
            with open(best_model_path, 'r') as f:
                saved_best = f.read().strip()
                if saved_best in cls._models:
                    return saved_best

        # 自动推荐
        recommendation = cls.recommend_best_model(warehouse_id, product_code)
        if 'error' not in recommendation:
            return recommendation['recommended_model']

        # 默认返回随机森林
        return 'rf'

    @classmethod
    def get_cv_results(cls):
        """获取交叉验证结果"""
        if not cls._metrics:
            return {'error': 'No models trained'}

        results = {}
        for model_name, metrics in cls._metrics.items():
            if model_name in ['trained_at', 'samples', 'feature_count']:
                continue
            if 'cv_mae' in metrics:
                results[model_name] = {
                    'cv_mae': metrics.get('cv_mae'),
                    'cv_mae_std': metrics.get('cv_mae_std'),
                    'test_mae': metrics.get('mae')
                }

        return results

    @classmethod
    def _create_weighted_ensemble(cls, forecasts_by_model, horizon_days):
        """创建加权集成预测"""
        if not forecasts_by_model:
            return []

        ensemble = []
        model_names = list(forecasts_by_model.keys())
        n_models = len(model_names)

        # 根据CV得分自动计算权重
        weights = {}
        for name in model_names:
            if name in cls._metrics and 'cv_mae' in cls._metrics[name]:
                cv_mae = cls._metrics[name]['cv_mae']
                weights[name] = 1.0 / (cv_mae + 1e-6)
            else:
                weights[name] = 1.0

        total = sum(weights.values())
        for name in weights:
            weights[name] /= total

        for i in range(horizon_days):
            weighted_sum = 0
            total_weight = 0
            quantities = []

            for model_name in model_names:
                if i < len(forecasts_by_model[model_name]):
                    q = forecasts_by_model[model_name][i]['predicted_quantity']
                    quantities.append(q)
                    weight = weights.get(model_name, 1.0 / n_models)
                    weighted_sum += q * weight
                    total_weight += weight

            if quantities:
                avg_quantity = np.mean(quantities)
                weighted_avg = weighted_sum / total_weight if total_weight > 0 else avg_quantity
                median_quantity = np.median(quantities)

                ensemble.append({
                    'date': forecasts_by_model[model_names[0]][i]['date'],
                    'day_of_week': forecasts_by_model[model_names[0]][i]['day_of_week'],
                    'predicted_quantity': round(weighted_avg, 2),
                    'avg_quantity': round(avg_quantity, 2),
                    'median_quantity': round(median_quantity, 2),
                    'min_quantity': round(min(quantities), 2),
                    'max_quantity': round(max(quantities), 2),
                    'std_quantity': round(np.std(quantities), 2),
                    'model_count': len(quantities),
                    'weights': {k: round(v, 4) for k, v in weights.items()}
                })

        return ensemble

    @classmethod
    def forecast_all_models(cls, warehouse_id, product_code, horizon_days=7, ensemble_method='weighted'):
        if not cls._models_loaded:
            cls.load_models()

        if not cls._models:
            return {'error': 'No models trained. Please train the models first.'}

        forecasts_by_model = {}
        for model_name in cls._models.keys():
            result = cls.forecast(warehouse_id, product_code, horizon_days, model_name)
            if 'error' not in result:
                forecasts_by_model[model_name] = result['forecasts']

        # 根据方法选择集成策略
        if ensemble_method == 'weighted':
            ensemble_forecasts = cls._create_weighted_ensemble(forecasts_by_model, horizon_days)
        else:
            ensemble_forecasts = cls._create_ensemble_forecast(forecasts_by_model, horizon_days)

        return {
            'forecasts_by_model': forecasts_by_model,
            'ensemble': ensemble_forecasts,
            'ensemble_method': ensemble_method,
            'horizon_days': horizon_days,
            'models_available': list(cls._models.keys())
        }

    @classmethod
    def save_models_with_version(cls, version_name=None):
        """保存模型带版本号"""
        import json

        if version_name is None:
            version_name = datetime.utcnow().strftime('%Y%m%d_%H%M%S')

        cls._ensure_models_dir()

        version_dir = os.path.join(MODELS_DIR, f'version_{version_name}')
        os.makedirs(version_dir, exist_ok=True)

        # 保存模型
        for model_name, model in cls._models.items():
            model_path = os.path.join(version_dir, f'model_{model_name}.pkl')
            joblib.dump(model, model_path)

        # 保存 scaler
        if cls._scaler:
            scaler_path = os.path.join(version_dir, 'scaler.pkl')
            joblib.dump(cls._scaler, scaler_path)

        # 保存元数据
        metadata = {
            'version': version_name,
            'saved_at': datetime.utcnow().isoformat(),
            'metrics': cls._metrics,
            'samples': cls._metrics.get('samples', 0) if cls._metrics else 0
        }
        metadata_path = os.path.join(version_dir, 'metadata.json')
        with open(metadata_path, 'w') as f:
            json.dump(metadata, f, indent=2, default=str)

        # 更新当前版本链接
        current_link = os.path.join(MODELS_DIR, 'current_version.txt')
        with open(current_link, 'w') as f:
            f.write(version_name)

        return {'version': version_name, 'path': version_dir}

    @classmethod
    def load_model_version(cls, version_name):
        """加载指定版本的模型"""
        version_dir = os.path.join(MODELS_DIR, f'version_{version_name}')

        if not os.path.exists(version_dir):
            return {'error': f'Version not found: {version_name}'}

        try:
            import json

            metadata_path = os.path.join(version_dir, 'metadata.json')
            with open(metadata_path, 'r') as f:
                metadata = json.load(f)

            cls._models = {}
            for model_name in cls.AVAILABLE_MODELS.keys():
                model_path = os.path.join(version_dir, f'model_{model_name}.pkl')
                if os.path.exists(model_path):
                    cls._models[model_name] = joblib.load(model_path)

            scaler_path = os.path.join(version_dir, 'scaler.pkl')
            if os.path.exists(scaler_path):
                cls._scaler = joblib.load(scaler_path)

            cls._metrics = metadata.get('metrics')

            return {
                'loaded_version': version_name,
                'metadata': metadata
            }
        except Exception as e:
            return {'error': str(e)}

    @classmethod
    def list_model_versions(cls):
        """列出所有模型版本"""
        import json

        versions = []

        for item in os.listdir(MODELS_DIR):
            if item.startswith('version_'):
                version_dir = os.path.join(MODELS_DIR, item)
                if os.path.isdir(version_dir):
                    metadata_path = os.path.join(version_dir, 'metadata.json')
                    if os.path.exists(metadata_path):
                        with open(metadata_path, 'r') as f:
                            metadata = json.load(f)
                        versions.append(metadata)

        versions.sort(key=lambda x: x.get('saved_at', ''), reverse=True)

        return {'versions': versions}
