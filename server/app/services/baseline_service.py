import numpy as np
from typing import List, Dict, Any, Optional
from datetime import datetime, timedelta
from app.utils.db import get_db


class BaselineService:
    @staticmethod
    def calculate_ma(quantities: List[float], window: int = 7) -> float:
        if not quantities:
            return 0.0
        if len(quantities) < window:
            return float(np.mean(quantities))
        return float(np.mean(quantities[-window:]))

    @staticmethod
    def calculate_wma(quantities: List[float], window: int = 7) -> float:
        if not quantities:
            return 0.0
        weights = np.arange(1, min(len(quantities), window) + 1)
        recent_quantities = quantities[-window:] if len(quantities) >= window else quantities
        if not recent_quantities:
            return 0.0
        weighted_mean = np.average(recent_quantities, weights=weights[:len(recent_quantities)])
        return float(weighted_mean)

    @staticmethod
    def get_historical_sales(
        warehouse_id: str,
        product_code: str,
        days: int = 30
    ) -> List[Dict[str, Any]]:
        db = get_db()
        start_date = datetime.utcnow() - timedelta(days=days)
        sales = list(db.sales_records.find({
            'warehouse_id': warehouse_id,
            'product_code': product_code,
            'created_at': {'$gte': start_date},
            'is_active': True
        }).sort('created_at', 1))
        return sales

    @staticmethod
    def forecast(
        warehouse_id: str,
        product_code: str,
        horizon_days: int = 7,
        window: int = 7,
        method: str = 'ma'
    ) -> Dict[str, Any]:
        try:
            historical_sales = BaselineService.get_historical_sales(
                warehouse_id, product_code, days=window + horizon_days
            )

            if not historical_sales:
                return {
                    'error': 'No historical sales data available',
                    'product_code': product_code,
                    'warehouse_id': warehouse_id,
                    'method': method,
                    'forecasts': []
                }

            quantities = [float(s.get('quantity', 0)) for s in historical_sales]

            if method == 'wma':
                base_value = BaselineService.calculate_wma(quantities, window)
            else:
                base_value = BaselineService.calculate_ma(quantities, window)

            forecasts = []
            for i in range(1, horizon_days + 1):
                forecast_date = datetime.utcnow() + timedelta(days=i)
                day_of_week = forecast_date.weekday()

                seasonal_factor = 1.0
                if day_of_week in [5, 6]:
                    seasonal_factor = 1.2

                predicted_quantity = base_value * seasonal_factor

                forecasts.append({
                    'date': forecast_date.strftime('%Y-%m-%d'),
                    'predicted_quantity': round(predicted_quantity, 2),
                    'method': method,
                    'window': window
                })

            return {
                'product_code': product_code,
                'warehouse_id': warehouse_id,
                'method': method,
                'base_value': round(base_value, 2),
                'forecasts': forecasts
            }

        except Exception as e:
            return {'error': str(e)}

    @staticmethod
    def calculate_mae(actual: List[float], predicted: List[float]) -> float:
        if len(actual) != len(predicted):
            min_len = min(len(actual), len(predicted))
            actual = actual[:min_len]
            predicted = predicted[:min_len]
        if not actual:
            return 0.0
        return float(np.mean(np.abs(np.array(actual) - np.array(predicted))))

    @staticmethod
    def calculate_rmse(actual: List[float], predicted: List[float]) -> float:
        if len(actual) != len(predicted):
            min_len = min(len(actual), len(predicted))
            actual = actual[:min_len]
            predicted = predicted[:min_len]
        if not actual:
            return 0.0
        return float(np.sqrt(np.mean((np.array(actual) - np.array(predicted)) ** 2)))

    @staticmethod
    def calculate_mape(actual: List[float], predicted: List[float]) -> float:
        if len(actual) != len(predicted):
            min_len = min(len(actual), len(predicted))
            actual = actual[:min_len]
            predicted = predicted[:min_len]

        actual = np.array(actual)
        predicted = np.array(predicted)

        mask = actual != 0
        if not np.any(mask):
            return 0.0

        return float(np.mean(np.abs((actual[mask] - predicted[mask]) / actual[mask])) * 100)

    @staticmethod
    def calculate_smape(actual: List[float], predicted: List[float]) -> float:
        if len(actual) != len(predicted):
            min_len = min(len(actual), len(predicted))
            actual = actual[:min_len]
            predicted = predicted[:min_len]

        actual = np.array(actual)
        predicted = np.array(predicted)

        denominator = (np.abs(actual) + np.abs(predicted)) / 2.0
        mask = denominator != 0

        if not np.any(mask):
            return 0.0

        return float(np.mean(np.abs(actual[mask] - predicted[mask]) / denominator[mask]) * 100)
