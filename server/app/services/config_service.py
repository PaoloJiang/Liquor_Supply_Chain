from typing import Dict, Any, Optional, List
from datetime import datetime
from app.models.config import SystemConfig, system_config
from app.utils.db import get_db


class ConfigService:
    @staticmethod
    def get_all_configs() -> Dict[str, Any]:
        return system_config.get_all()

    @staticmethod
    def get_config(key: str, default: Any = None) -> Any:
        return system_config.get(key, default)

    @staticmethod
    def update_configs(updates: Dict[str, Any]) -> Dict[str, Any]:
        return system_config.update(updates)

    @staticmethod
    def reset_configs() -> Dict[str, Any]:
        return system_config.reset()

    @staticmethod
    def get_defaults() -> Dict[str, Any]:
        return SystemConfig.get_all_defaults()

    @staticmethod
    def get_ml_params() -> Dict[str, Any]:
        return {
            'default_horizon_days': system_config.get('default_horizon_days', 7),
            'default_lead_time_days': system_config.get('default_lead_time_days', 7),
            'safety_stock_days': system_config.get('safety_stock_days', 3),
            'forecast_baseline_window': system_config.get('forecast_baseline_window', 7)
        }

    @staticmethod
    def get_replenishment_params() -> Dict[str, Any]:
        return {
            'near_expiry_days': system_config.get('near_expiry_days', 30),
            'default_lead_time_days': system_config.get('default_lead_time_days', 7),
            'safety_stock_days': system_config.get('safety_stock_days', 3),
            'default_order_cycle_days': system_config.get('default_order_cycle_days', 7),
            'low_stock_threshold_multiplier': system_config.get('low_stock_threshold_multiplier', 1.2),
            'replenishment_auto_approve': system_config.get('replenishment_auto_approve', False)
        }

    @staticmethod
    def get_system_params() -> Dict[str, Any]:
        return {
            'max_batch_quantity': system_config.get('max_batch_quantity', 10000),
            'session_timeout_hours': system_config.get('session_timeout_hours', 24)
        }

    @staticmethod
    def get_config_metadata() -> List[Dict[str, Any]]:
        return [
            {
                'key': 'near_expiry_days',
                'name': '临期天数阈值',
                'description': '商品到期前多少天显示为临期',
                'type': 'integer',
                'default': 30,
                'min': 1,
                'max': 365,
                'category': 'inventory'
            },
            {
                'key': 'safety_stock_days',
                'name': '安全库存天数',
                'description': '安全库存计算的天数倍数',
                'type': 'integer',
                'default': 3,
                'min': 1,
                'max': 30,
                'category': 'replenishment'
            },
            {
                'key': 'default_lead_time_days',
                'name': '默认供货周期',
                'description': '供应商默认供货天数',
                'type': 'integer',
                'default': 7,
                'min': 1,
                'max': 90,
                'category': 'replenishment'
            },
            {
                'key': 'default_horizon_days',
                'name': '默认预测周期',
                'description': '默认预测未来天数',
                'type': 'integer',
                'default': 7,
                'min': 1,
                'max': 90,
                'category': 'forecast'
            },
            {
                'key': 'default_order_cycle_days',
                'name': '默认订货周期',
                'description': '常规订货周期天数',
                'type': 'integer',
                'default': 7,
                'min': 1,
                'max': 90,
                'category': 'replenishment'
            },
            {
                'key': 'forecast_baseline_window',
                'name': '基线窗口大小',
                'description': '移动平均基线的历史数据天数',
                'type': 'integer',
                'default': 7,
                'min': 3,
                'max': 30,
                'category': 'forecast'
            },
            {
                'key': 'low_stock_threshold_multiplier',
                'name': '低库存阈值倍数',
                'description': '低于安全库存多少倍时触发预警',
                'type': 'float',
                'default': 1.2,
                'min': 0.5,
                'max': 5.0,
                'category': 'inventory'
            },
            {
                'key': 'replenishment_auto_approve',
                'name': '自动审批补货',
                'description': '是否自动审批补货建议',
                'type': 'boolean',
                'default': False,
                'category': 'replenishment'
            },
            {
                'key': 'max_batch_quantity',
                'name': '大批量最大数量',
                'description': '大批量销售单最大商品数量',
                'type': 'integer',
                'default': 10000,
                'min': 100,
                'max': 100000,
                'category': 'system'
            },
            {
                'key': 'session_timeout_hours',
                'name': '会话超时时间',
                'description': '用户会话超时时间（小时）',
                'type': 'integer',
                'default': 24,
                'min': 1,
                'max': 168,
                'category': 'system'
            }
        ]
