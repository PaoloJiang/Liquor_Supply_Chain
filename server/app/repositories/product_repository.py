from typing import List, Optional
from .base import BaseRepository


class ProductRepository(BaseRepository):
    def __init__(self):
        super().__init__()
        self.collection_name = 'products'

    def find_by_code(self, product_code: str) -> Optional[dict]:
        return self.find_one(self.collection_name, {'product_code': product_code})

    def find_by_id(self, product_id: str) -> Optional[dict]:
        return super().find_by_id(self.collection_name, product_id)

    def find_all(
        self,
        skip: int = 0,
        limit: int = 50,
        category: str = None,
        is_active: bool = True
    ) -> List[dict]:
        query = {}
        if is_active is not None:
            query['is_active'] = is_active
        if category:
            query['category'] = category
        return super().find_all(self.collection_name, query, skip, limit)

    def count(self, category: str = None, is_active: bool = True) -> int:
        query = {}
        if is_active is not None:
            query['is_active'] = is_active
        if category:
            query['category'] = category
        return super().count(self.collection_name, query)

    def create(self, data: dict) -> dict:
        return super().create(self.collection_name, data)

    def update(self, product_id: str, data: dict) -> Optional[dict]:
        return super().update(self.collection_name, product_id, data)

    def delete(self, product_id: str, soft: bool = True) -> bool:
        return super().delete(self.collection_name, product_id, soft)

    def get_categories(self) -> List[str]:
        collection = self.get_collection(self.collection_name)
        return collection.distinct('category', {'is_active': True})

    def find_by_supplier(self, supplier: str) -> List[dict]:
        return self.find_all(query={'supplier': supplier, 'is_active': True})
