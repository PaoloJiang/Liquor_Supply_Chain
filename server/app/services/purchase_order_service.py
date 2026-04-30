from typing import Dict, Any, List, Optional
from datetime import datetime
from bson import ObjectId
from app.models.purchase_order import PurchaseOrder
from app.utils.db import get_db
from app.utils.validators import serialize_doc


class PurchaseOrderService:
    def __init__(self):
        self.collection_name = 'purchase_orders'

    def get_collection(self):
        return get_db()[self.collection_name]

    def create(
        self,
        supplier_id: str,
        warehouse_id: str,
        items: List[Dict[str, Any]],
        notes: str = '',
        created_by: str = ''
    ) -> Dict[str, Any]:
        order_data = PurchaseOrder.create(
            supplier_id=supplier_id,
            warehouse_id=warehouse_id,
            items=items,
            notes=notes,
            created_by=created_by
        )

        collection = self.get_collection()
        result = collection.insert_one(order_data)
        order_data['_id'] = result.inserted_id

        return serialize_doc(order_data)

    def get_by_id(self, order_id: str) -> Optional[Dict[str, Any]]:
        collection = self.get_collection()
        try:
            object_id = ObjectId(order_id)
        except Exception:
            return None

        order = collection.find_one({'_id': object_id, 'is_active': True})
        return serialize_doc(order) if order else None

    def get_by_order_number(self, order_number: str) -> Optional[Dict[str, Any]]:
        collection = self.get_collection()
        order = collection.find_one({'order_number': order_number, 'is_active': True})
        return serialize_doc(order) if order else None

    def get_all(
        self,
        skip: int = 0,
        limit: int = 50,
        status: str = None,
        supplier_id: str = None,
        warehouse_id: str = None,
        start_date: datetime = None,
        end_date: datetime = None
    ) -> List[Dict[str, Any]]:
        collection = self.get_collection()
        query = {'is_active': True}

        if status:
            query['status'] = status
        if supplier_id:
            query['supplier_id'] = supplier_id
        if warehouse_id:
            query['warehouse_id'] = warehouse_id
        if start_date or end_date:
            query['created_at'] = {}
            if start_date:
                query['created_at']['$gte'] = start_date
            if end_date:
                query['created_at']['$lte'] = end_date

        orders = list(collection.find(query).sort('created_at', -1).skip(skip).limit(limit))
        return [serialize_doc(order) for order in orders]

    def count(
        self,
        status: str = None,
        supplier_id: str = None,
        warehouse_id: str = None
    ) -> int:
        collection = self.get_collection()
        query = {'is_active': True}

        if status:
            query['status'] = status
        if supplier_id:
            query['supplier_id'] = supplier_id
        if warehouse_id:
            query['warehouse_id'] = warehouse_id

        return collection.count_documents(query)

    def update(
        self,
        order_id: str,
        updates: Dict[str, Any]
    ) -> Optional[Dict[str, Any]]:
        collection = self.get_collection()
        try:
            object_id = ObjectId(order_id)
        except Exception:
            return None

        order = collection.find_one({'_id': object_id, 'is_active': True})
        if not order:
            return None

        if not PurchaseOrder.can_edit(order['status']):
            raise ValueError(f'Cannot edit order in status: {order["status"]}')

        allowed_fields = ['items', 'notes', 'supplier_id', 'warehouse_id']
        filtered_updates = {k: v for k, v in updates.items() if k in allowed_fields}

        if 'items' in filtered_updates:
            filtered_updates['total_quantity'] = sum(
                item.get('quantity', 0) for item in filtered_updates['items']
            )
            filtered_updates['total_amount'] = sum(
                item.get('quantity', 0) * item.get('unit_price', 0)
                for item in filtered_updates['items']
            )

        filtered_updates['updated_at'] = datetime.utcnow()

        collection.update_one({'_id': object_id}, {'$set': filtered_updates})

        return self.get_by_id(order_id)

    def confirm(self, order_id: str) -> Optional[Dict[str, Any]]:
        collection = self.get_collection()
        try:
            object_id = ObjectId(order_id)
        except Exception:
            return None

        order = collection.find_one({'_id': object_id, 'is_active': True})
        if not order:
            return None

        if not PurchaseOrder.validate_status_transition(order['status'], 'confirmed'):
            raise ValueError(f'Cannot transition from {order["status"]} to confirmed')

        collection.update_one(
            {'_id': object_id},
            {
                '$set': {
                    'status': 'confirmed',
                    'confirmed_at': datetime.utcnow(),
                    'updated_at': datetime.utcnow()
                }
            }
        )

        return self.get_by_id(order_id)

    def cancel(self, order_id: str, reason: str = '') -> Optional[Dict[str, Any]]:
        collection = self.get_collection()
        try:
            object_id = ObjectId(order_id)
        except Exception:
            return None

        order = collection.find_one({'_id': object_id, 'is_active': True})
        if not order:
            return None

        if not PurchaseOrder.can_cancel(order['status']):
            raise ValueError(f'Cannot cancel order in status: {order["status"]}')

        collection.update_one(
            {'_id': object_id},
            {
                '$set': {
                    'status': 'cancelled',
                    'cancelled_reason': reason,
                    'updated_at': datetime.utcnow()
                }
            }
        )

        return self.get_by_id(order_id)

    def receive(
        self,
        order_id: str,
        received_items: List[Dict[str, Any]]
    ) -> Optional[Dict[str, Any]]:
        collection = self.get_collection()
        try:
            object_id = ObjectId(order_id)
        except Exception:
            return None

        order = collection.find_one({'_id': object_id, 'is_active': True})
        if not order:
            return None

        if not PurchaseOrder.can_receive(order['status']):
            raise ValueError(f'Cannot receive order in status: {order["status"]}')

        received_qty_map = {item['product_code']: item['quantity'] for item in received_items}

        updated_items = []
        total_received_qty = 0
        total_received_amount = 0

        for item in order['items']:
            received_qty = received_qty_map.get(item['product_code'], 0)
            item['received_quantity'] = item.get('received_quantity', 0) + received_qty
            updated_items.append(item)
            total_received_qty += item['received_quantity']
            total_received_amount += item['received_quantity'] * item.get('unit_price', 0)

        all_received = all(
            item.get('received_quantity', 0) >= item.get('quantity', 0)
            for item in updated_items
        )

        new_status = 'received' if all_received else 'partial'

        collection.update_one(
            {'_id': object_id},
            {
                '$set': {
                    'items': updated_items,
                    'status': new_status,
                    'received_quantity': total_received_qty,
                    'received_amount': total_received_amount,
                    'received_at': datetime.utcnow() if new_status == 'received' else None,
                    'updated_at': datetime.utcnow()
                }
            }
        )

        return self.get_by_id(order_id)

    def delete(self, order_id: str) -> bool:
        collection = self.get_collection()
        try:
            object_id = ObjectId(order_id)
        except Exception:
            return False

        result = collection.update_one(
            {'_id': object_id},
            {'$set': {'is_active': False, 'updated_at': datetime.utcnow()}}
        )

        return result.modified_count > 0

    @staticmethod
    def from_replenishment_suggestion(suggestion: Dict[str, Any], warehouse_id: str) -> Dict[str, Any]:
        items = [{
            'product_code': suggestion.get('product_code'),
            'product_name': suggestion.get('product_name', ''),
            'quantity': suggestion.get('recommended_order_qty', 0),
            'unit_price': 0,
            'received_quantity': 0
        }]

        return PurchaseOrder.create(
            supplier_id='',
            warehouse_id=warehouse_id,
            items=items,
            notes=f'Auto-generated from replenishment suggestion for {suggestion.get("product_code")}',
            created_by='system'
        )
