from typing import Dict, Any, Optional
from datetime import datetime
from app.utils.db import get_db
from app.utils.validators import serialize_doc


class SystemConfig:
    DEFAULT_CONFIG = {
        'near_expiry_days': 30,
        'safety_stock_days': 3,
        'default_lead_time_days': 7,
        'default_horizon_days': 7,
        'default_order_cycle_days': 7,
        'low_stock_threshold_multiplier': 1.2,
        'forecast_baseline_window': 7,
        'replenishment_auto_approve': False,
        'max_batch_quantity': 10000,
        'session_timeout_hours': 24
    }

    def __init__(self):
        self.collection_name = 'system_config'
        self._cache = None
        self._cache_time = None

    def get_collection(self):
        return get_db()[self.collection_name]

    def get_all(self, use_cache: bool = True) -> Dict[str, Any]:
        if use_cache and self._cache and self._cache_time:
            cache_age = (datetime.utcnow() - self._cache_time).total_seconds()
            if cache_age < 60:
                return self._cache.copy()

        collection = self.get_collection()
        config_doc = collection.find_one({'type': 'system_config'})

        if not config_doc:
            config_doc = {
                'type': 'system_config',
                'values': self.DEFAULT_CONFIG.copy(),
                'created_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }
            collection.insert_one(config_doc)

        result = config_doc.get('values', self.DEFAULT_CONFIG.copy())
        self._cache = result.copy()
        self._cache_time = datetime.utcnow()
        return result

    def get(self, key: str, default: Any = None) -> Any:
        config = self.get_all()
        return config.get(key, default)

    def update(self, updates: Dict[str, Any]) -> Dict[str, Any]:
        collection = self.get_collection()
        updates_clean = {k: v for k, v in updates.items() if k in self.DEFAULT_CONFIG}

        if not updates_clean:
            return self.get_all()

        collection.update_one(
            {'type': 'system_config'},
            {
                '$set': {
                    'values': {**self.get_all(), **updates_clean},
                    'updated_at': datetime.utcnow()
                }
            },
            upsert=True
        )

        self._cache = None
        self._cache_time = None

        return self.get_all()

    def reset(self) -> Dict[str, Any]:
        collection = self.get_collection()
        collection.update_one(
            {'type': 'system_config'},
            {
                '$set': {
                    'values': self.DEFAULT_CONFIG.copy(),
                    'updated_at': datetime.utcnow()
                }
            },
            upsert=True
        )

        self._cache = None
        self._cache_time = None

        return self.get_all()

    @classmethod
    def get_default(cls, key: str, default: Any = None) -> Any:
        return cls.DEFAULT_CONFIG.get(key, default)

    @classmethod
    def get_all_defaults(cls) -> Dict[str, Any]:
        return cls.DEFAULT_CONFIG.copy()


system_config = SystemConfig()
