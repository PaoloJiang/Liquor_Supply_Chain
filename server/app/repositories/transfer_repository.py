from typing import List, Optional
from datetime import datetime
from .base import BaseRepository


class TransferRepository(BaseRepository):
    STATUS_PENDING = 'pending'
    STATUS_SHIPPED = 'shipped'
    STATUS_IN_TRANSIT = 'in_transit'
    STATUS_RECEIVED = 'received'
    STATUS_CANCELLED = 'cancelled'

    def __init__(self):
        super().__init__()
        self.collection_name = 'transfers'

    def find_by_id(self, transfer_id: str) -> Optional[dict]:
        return super().find_by_id(self.collection_name, transfer_id)

    def find_all(
        self,
        skip: int = 0,
        limit: int = 50,
        status: str = None,
        from_warehouse_id: str = None,
        to_warehouse_id: str = None,
        product_code: str = None,
        start_date: datetime = None,
        end_date: datetime = None
    ) -> List[dict]:
        query = {}
        if status:
            query['status'] = status
        if from_warehouse_id:
            query['from_warehouse_id'] = from_warehouse_id
        if to_warehouse_id:
            query['to_warehouse_id'] = to_warehouse_id
        if product_code:
            query['product_code'] = product_code
        if start_date or end_date:
            query['created_at'] = {}
            if start_date:
                query['created_at']['$gte'] = start_date
            if end_date:
                query['created_at']['$lte'] = end_date

        return super().find_all(
            self.collection_name,
            query,
            skip,
            limit,
            sort=[('created_at', -1)]
        )

    def count(
        self,
        status: str = None,
        from_warehouse_id: str = None,
        to_warehouse_id: str = None,
        product_code: str = None
    ) -> int:
        query = {}
        if status:
            query['status'] = status
        if from_warehouse_id:
            query['from_warehouse_id'] = from_warehouse_id
        if to_warehouse_id:
            query['to_warehouse_id'] = to_warehouse_id
        if product_code:
            query['product_code'] = product_code
        return super().count(self.collection_name, query)

    def create(self, data: dict) -> dict:
        data['status'] = self.STATUS_PENDING
        data['shipped_at'] = None
        data['received_at'] = None
        return super().create(self.collection_name, data)

    def update_status(
        self,
        transfer_id: str,
        new_status: str,
        additional_data: dict = None
    ) -> Optional[dict]:
        if new_status not in [self.STATUS_PENDING, self.STATUS_SHIPPED,
                              self.STATUS_IN_TRANSIT, self.STATUS_RECEIVED,
                              self.STATUS_CANCELLED]:
            raise ValueError(f'Invalid status: {new_status}')

        update_data = {'status': new_status}
        if new_status == self.STATUS_SHIPPED:
            update_data['shipped_at'] = datetime.utcnow()
        elif new_status == self.STATUS_RECEIVED:
            update_data['received_at'] = datetime.utcnow()

        if additional_data:
            update_data.update(additional_data)

        return self.update(self.collection_name, transfer_id, update_data)

    def cancel(self, transfer_id: str, reason: str = '') -> Optional[dict]:
        return self.update(self.collection_name, transfer_id, {
            'status': self.STATUS_CANCELLED,
            'cancelled_reason': reason
        })

    def find_pending(self, skip: int = 0, limit: int = 50) -> List[dict]:
        return self.find_all(skip=skip, limit=limit, status=self.STATUS_PENDING)

    def find_shipped(self, skip: int = 0, limit: int = 50) -> List[dict]:
        return self.find_all(skip=skip, limit=limit, status=self.STATUS_SHIPPED)

    def find_received(self, skip: int = 0, limit: int = 50) -> List[dict]:
        return self.find_all(skip=skip, limit=limit, status=self.STATUS_RECEIVED)
