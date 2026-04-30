from typing import Dict, Any, List, Optional
from datetime import datetime
from enum import Enum


class PurchaseOrderStatus(Enum):
    DRAFT = 'draft'
    CONFIRMED = 'confirmed'
    PARTIAL = 'partial'
    RECEIVED = 'received'
    CANCELLED = 'cancelled'


class PurchaseOrder:
    STATUS_DRAFT = 'draft'
    STATUS_CONFIRMED = 'confirmed'
    STATUS_PARTIAL = 'partial'
    STATUS_RECEIVED = 'received'
    STATUS_CANCELLED = 'cancelled'

    VALID_STATUSES = ['draft', 'confirmed', 'partial', 'received', 'cancelled']

    STATUS_TRANSITIONS = {
        'draft': ['confirmed', 'cancelled'],
        'confirmed': ['partial', 'received', 'cancelled'],
        'partial': ['partial', 'received', 'cancelled'],
        'received': [],
        'cancelled': []
    }

    @staticmethod
    def create(
        supplier_id: str,
        warehouse_id: str,
        items: List[Dict[str, Any]],
        notes: str = '',
        created_by: str = ''
    ) -> Dict[str, Any]:
        now = datetime.utcnow()
        return {
            'order_number': PurchaseOrder._generate_order_number(),
            'supplier_id': supplier_id,
            'warehouse_id': warehouse_id,
            'items': items,
            'notes': notes,
            'status': PurchaseOrder.STATUS_DRAFT,
            'total_quantity': sum(item.get('quantity', 0) for item in items),
            'total_amount': sum(item.get('quantity', 0) * item.get('unit_price', 0) for item in items),
            'received_quantity': 0,
            'received_amount': 0,
            'created_by': created_by,
            'created_at': now,
            'updated_at': now,
            'confirmed_at': None,
            'received_at': None,
            'is_active': True
        }

    @staticmethod
    def _generate_order_number() -> str:
        from datetime import datetime
        import random
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M')
        random_suffix = ''.join(random.choices('0123456789', k=4))
        return f'PO-{timestamp}-{random_suffix}'

    @staticmethod
    def validate_status_transition(current_status: str, new_status: str) -> bool:
        if current_status not in PurchaseOrder.STATUS_TRANSITIONS:
            return False
        return new_status in PurchaseOrder.STATUS_TRANSITIONS[current_status]

    @staticmethod
    def can_edit(status: str) -> bool:
        return status == PurchaseOrder.STATUS_DRAFT

    @staticmethod
    def can_cancel(status: str) -> bool:
        return status not in [PurchaseOrder.STATUS_RECEIVED, PurchaseOrder.STATUS_CANCELLED]

    @staticmethod
    def can_receive(status: str) -> bool:
        return status in [PurchaseOrder.STATUS_CONFIRMED, PurchaseOrder.STATUS_PARTIAL]
