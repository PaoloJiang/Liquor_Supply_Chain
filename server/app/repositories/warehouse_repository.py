from typing import List, Optional
from .base import BaseRepository


class WarehouseRepository(BaseRepository):
    def __init__(self):
        super().__init__()
        self.collection_name = 'warehouses'

    def find_by_id(self, warehouse_id: str) -> Optional[dict]:
        return super().find_by_id(self.collection_name, warehouse_id)

    def find_by_code(self, warehouse_code: str) -> Optional[dict]:
        return self.find_one(self.collection_name, {'warehouse_code': warehouse_code})

    def find_all(
        self,
        skip: int = 0,
        limit: int = 50,
        city: str = None,
        is_active: bool = True
    ) -> List[dict]:
        query = {}
        if is_active is not None:
            query['is_active'] = is_active
        if city:
            query['city'] = city
        return super().find_all(self.collection_name, query, skip, limit)

    def count(self, city: str = None, is_active: bool = True) -> int:
        query = {}
        if is_active is not None:
            query['is_active'] = is_active
        if city:
            query['city'] = city
        return super().count(self.collection_name, query)

    def create(self, data: dict) -> dict:
        return super().create(self.collection_name, data)

    def update(self, warehouse_id: str, data: dict) -> Optional[dict]:
        return super().update(self.collection_name, warehouse_id, data)

    def delete(self, warehouse_id: str, soft: bool = True) -> bool:
        return super().delete(self.collection_name, warehouse_id, soft)

    def get_cities(self) -> List[str]:
        collection = self.get_collection(self.collection_name)
        return collection.distinct('city', {'is_active': True})

    def update_status(self, warehouse_id: str, is_active: bool) -> bool:
        return self.update_one(
            self.collection_name,
            {'_id': self.to_object_id(warehouse_id)},
            {'is_active': is_active}
        ) > 0
