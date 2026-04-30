from typing import List, Optional
from datetime import datetime, timedelta
from .base import BaseRepository


class InventoryRepository(BaseRepository):
    def __init__(self):
        super().__init__()
        self.collection_name = 'inventory'

    def find_by_id(self, inventory_id: str) -> Optional[dict]:
        return super().find_by_id(self.collection_name, inventory_id)

    def find_by_warehouse_product(
        self,
        warehouse_id: str,
        product_id: str
    ) -> Optional[dict]:
        return self.find_one(self.collection_name, {
            'warehouse_id': warehouse_id,
            'product_id': product_id
        })

    def find_by_warehouse(
        self,
        warehouse_id: str,
        skip: int = 0,
        limit: int = 50,
        low_stock_only: bool = False
    ) -> List[dict]:
        query = {'warehouse_id': warehouse_id}
        if low_stock_only:
            query['$expr'] = {'$lt': ['$current_stock', '$reorder_point']}
        return super().find_all(self.collection_name, query, skip, limit)

    def find_all(
        self,
        skip: int = 0,
        limit: int = 100,
        warehouse_id: str = None,
        low_stock_only: bool = False
    ) -> List[dict]:
        query = {}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id
        if low_stock_only:
            query['$expr'] = {'$lt': ['$current_stock', '$reorder_point']}
        return super().find_all(self.collection_name, query, skip, limit)

    def count(self, warehouse_id: str = None, low_stock_only: bool = False) -> int:
        query = {}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id
        if low_stock_only:
            query['$expr'] = {'$lt': ['$current_stock', '$reorder_point']}
        return super().count(self.collection_name, query)

    def get_or_create(
        self,
        warehouse_id: str,
        product_id: str,
        product_code: str
    ) -> dict:
        existing = self.find_by_warehouse_product(warehouse_id, product_id)
        if existing:
            return existing

        data = {
            'warehouse_id': warehouse_id,
            'product_id': product_id,
            'product_code': product_code,
            'current_stock': 0,
            'reserved_stock': 0,
            'in_transit_stock': 0,
            'available_stock': 0,
            'safety_stock': 0,
            'reorder_point': 0,
            'last_updated': datetime.utcnow()
        }
        return super().create(self.collection_name, data)

    def update_stock(
        self,
        warehouse_id: str,
        product_id: str,
        product_code: str,
        quantity_change: int,
        change_type: str = 'in'
    ) -> dict:
        inventory = self.get_or_create(warehouse_id, product_id, product_code)

        if change_type == 'in':
            new_stock = inventory['current_stock'] + quantity_change
        elif change_type == 'out':
            new_stock = inventory['current_stock'] - quantity_change
            if new_stock < 0:
                raise ValueError(
                    f'Insufficient stock. Current: {inventory["current_stock"]}, '
                    f'Requested: {quantity_change}'
                )
        elif change_type == 'in_transit':
            new_stock = inventory['current_stock']
            new_in_transit = inventory['in_transit_stock'] + quantity_change
            self.update_one(
                self.collection_name,
                {'warehouse_id': warehouse_id, 'product_id': product_id},
                {'in_transit_stock': new_in_transit}
            )
            return self.find_by_warehouse_product(warehouse_id, product_id)
        elif change_type == 'receive_transit':
            new_stock = inventory['current_stock'] + quantity_change
            new_in_transit = max(0, inventory['in_transit_stock'] - quantity_change)
            self.update_one(
                self.collection_name,
                {'warehouse_id': warehouse_id, 'product_id': product_id},
                {
                    'current_stock': new_stock,
                    'in_transit_stock': new_in_transit,
                    'available_stock': new_stock - inventory['reserved_stock'] - new_in_transit
                }
            )
            return self.find_by_warehouse_product(warehouse_id, product_id)
        else:
            raise ValueError(f'Unknown change_type: {change_type}')

        self.update_one(
            self.collection_name,
            {'warehouse_id': warehouse_id, 'product_id': product_id},
            {
                'current_stock': new_stock,
                'available_stock': new_stock - inventory['reserved_stock'] - inventory['in_transit_stock']
            }
        )
        return self.find_by_warehouse_product(warehouse_id, product_id)

    def get_low_stock(self, warehouse_id: str = None, limit: int = 50) -> List[dict]:
        query = {'$expr': {'$lt': ['$current_stock', '$reorder_point']}}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id
        collection = self.get_collection(self.collection_name)
        return self.serialize_list(list(collection.find(query).limit(limit)))

    def update_reorder_point(
        self,
        warehouse_id: str,
        product_id: str,
        reorder_point: float,
        safety_stock: float = None
    ) -> bool:
        update_data = {'reorder_point': reorder_point}
        if safety_stock is not None:
            update_data['safety_stock'] = safety_stock
        return self.update_one(
            self.collection_name,
            {'warehouse_id': warehouse_id, 'product_id': product_id},
            update_data
        ) > 0

    def get_near_expiry(
        self,
        product_id: str,
        warehouse_id: str,
        days_threshold: int = 30
    ) -> List[dict]:
        collection = self.get_collection('inventory_logs')
        threshold_date = datetime.utcnow() + timedelta(days=days_threshold)
        logs = list(collection.find({
            'product_id': product_id,
            'warehouse_id': warehouse_id,
            'expiry_date': {'$ne': None, '$lte': threshold_date}
        }).sort('expiry_date', 1))
        return self.serialize_list(logs)
