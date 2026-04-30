import numpy as np
from datetime import datetime, timedelta
from typing import List, Optional, Callable
from app.utils.db import get_db


class ReplenishmentService:
    DEFAULT_AVG_USAGE = 10.0
    
    @staticmethod
    def calculate_adu(forecasts: List[dict]) -> float:
        if not forecasts:
            return 0.0
        quantities = [f.get('predicted_quantity', 0) for f in forecasts if f.get('predicted_quantity', 0) > 0]
        if not quantities:
            return 0.0
        return float(np.mean(quantities))

    @staticmethod
    def calculate_adu_from_sales(product_code: str, warehouse_id: str, days: int = 30) -> float:
        try:
            db = get_db()
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)
            
            pipeline = [
                {
                    '$match': {
                        'product_code': product_code,
                        'warehouse_id': warehouse_id,
                        'sale_date': {'$gte': start_date, '$lte': end_date}
                    }
                },
                {
                    '$group': {
                        '_id': None,
                        'total_quantity': {'$sum': '$quantity'},
                        'days': {'$sum': 1}
                    }
                }
            ]
            
            result = list(db.sales_records.aggregate(pipeline))
            if result and result[0]['days'] > 0:
                return result[0]['total_quantity'] / min(result[0]['days'], days)
            return 0.0
        except Exception:
            return 0.0

    @staticmethod
    def calculate_safety_stock(
        avg_daily_usage: float,
        safety_stock_days: int = 3
    ) -> float:
        if avg_daily_usage <= 0:
            avg_daily_usage = ReplenishmentService.DEFAULT_AVG_USAGE
        return avg_daily_usage * safety_stock_days

    @staticmethod
    def calculate_rop(
        avg_daily_usage: float,
        lead_time_days: int = 7,
        safety_stock: float = None,
        safety_stock_days: int = 3
    ) -> float:
        if safety_stock is None:
            safety_stock = ReplenishmentService.calculate_safety_stock(avg_daily_usage, safety_stock_days)
        if avg_daily_usage <= 0:
            avg_daily_usage = ReplenishmentService.DEFAULT_AVG_USAGE
        return (avg_daily_usage * lead_time_days) + safety_stock

    @staticmethod
    def calculate_recommended_order(
        current_stock: float,
        in_transit_stock: float,
        reorder_point: float,
        avg_daily_usage: float,
        order_cycle_days: int = 7
    ) -> int:
        available = current_stock + in_transit_stock
        if available >= reorder_point:
            return 0

        deficit = reorder_point - available
        if avg_daily_usage <= 0:
            avg_daily_usage = ReplenishmentService.DEFAULT_AVG_USAGE
        recommended = deficit + (avg_daily_usage * order_cycle_days)
        return max(1, int(np.ceil(recommended)))

    @staticmethod
    def determine_urgency(
        current_stock: float,
        safety_stock: float,
        reorder_point: float
    ) -> str:
        if current_stock <= 0:
            return 'critical'
        elif current_stock < safety_stock:
            return 'high'
        elif current_stock < reorder_point:
            return 'normal'
        else:
            return 'low'

    @classmethod
    def generate_suggestion(
        cls,
        warehouse_id: str,
        product_code: str,
        product_name: str,
        category: str,
        forecasts: List[dict],
        inventory_data: dict,
        lead_time_days: int = 7,
        safety_stock_days: int = 3,
        order_cycle_days: int = 7,
        use_ml_forecast: bool = True
    ) -> dict:
        avg_daily_usage = cls.calculate_adu(forecasts) if use_ml_forecast else 0.0
        
        if avg_daily_usage <= 0:
            avg_daily_usage = cls.calculate_adu_from_sales(product_code, warehouse_id)
        
        if avg_daily_usage <= 0:
            avg_daily_usage = cls.DEFAULT_AVG_USAGE
        
        safety_stock = inventory_data.get('safety_stock') or cls.calculate_safety_stock(
            avg_daily_usage, safety_stock_days
        )
        reorder_point = cls.calculate_rop(
            avg_daily_usage,
            lead_time_days,
            safety_stock,
            safety_stock_days
        )

        current_stock = inventory_data.get('current_stock', 0) or 0
        in_transit_stock = inventory_data.get('in_transit_stock', 0) or 0
        available_stock = current_stock + in_transit_stock

        recommended_order = cls.calculate_recommended_order(
            current_stock,
            in_transit_stock,
            reorder_point,
            avg_daily_usage,
            order_cycle_days
        )

        urgency = cls.determine_urgency(current_stock, safety_stock, reorder_point)

        return {
            'warehouse_id': warehouse_id,
            'product_code': product_code,
            'product_name': product_name,
            'category': category,
            'current_stock': int(current_stock),
            'in_transit_stock': int(in_transit_stock),
            'available_stock': int(available_stock),
            'safety_stock': round(safety_stock, 2),
            'reorder_point': round(reorder_point, 2),
            'avg_daily_usage': round(avg_daily_usage, 2),
            'lead_time_days': lead_time_days,
            'recommended_order_qty': recommended_order,
            'urgency': urgency,
            'needs_replenishment': available_stock < reorder_point,
            'data_source': 'ml_forecast' if use_ml_forecast and forecasts else 'historical_sales'
        }

    @classmethod
    def generate_suggestions_batch(
        cls,
        ml_forecast_func: Callable,
        inventory_items: List[dict],
        products_map: dict,
        warehouse_id: str = None,
        lead_time_days: int = 7,
        safety_stock_days: int = 3,
        order_cycle_days: int = 7,
        horizon_days: int = 7
    ) -> dict:
        suggestions = []
        errors = []
        processed_count = 0
        
        for item in inventory_items:
            try:
                product_code = item.get('product_code')
                if not product_code:
                    continue
                    
                wh_id = item.get('warehouse_id') or warehouse_id
                if not wh_id:
                    continue

                product = products_map.get(product_code)
                if not product:
                    continue

                forecasts = []
                use_ml_forecast = False
                
                try:
                    if ml_forecast_func:
                        forecast_result = ml_forecast_func(
                            warehouse_id=wh_id,
                            product_code=product_code,
                            horizon_days=horizon_days,
                            model_type='rf'
                        )
                        if 'error' not in forecast_result:
                            forecasts = forecast_result.get('forecasts', [])
                            use_ml_forecast = True
                except Exception as e:
                    errors.append(f"Forecast error for {product_code}: {str(e)}")

                suggestion = cls.generate_suggestion(
                    warehouse_id=wh_id,
                    product_code=product_code,
                    product_name=product.get('name', ''),
                    category=product.get('category', ''),
                    forecasts=forecasts,
                    inventory_data=item,
                    lead_time_days=lead_time_days,
                    safety_stock_days=safety_stock_days,
                    order_cycle_days=order_cycle_days,
                    use_ml_forecast=use_ml_forecast
                )

                if suggestion['needs_replenishment'] and suggestion['recommended_order_qty'] > 0:
                    suggestions.append(suggestion)
                    
                processed_count += 1
                
            except Exception as e:
                errors.append(f"Error processing item: {str(e)}")
                continue

        suggestions.sort(
            key=lambda x: (
                {'critical': 3, 'high': 2, 'normal': 1, 'low': 0}.get(x['urgency'], 0),
                -x['current_stock']
            ),
            reverse=True
        )

        return {
            'suggestions': suggestions,
            'total': len(suggestions),
            'high_priority': len([s for s in suggestions if s['urgency'] in ['high', 'critical']]),
            'normal_priority': len([s for s in suggestions if s['urgency'] == 'normal']),
            'processed_items': processed_count,
            'errors': errors[:10],
            'generated_at': datetime.utcnow().isoformat()
        }
