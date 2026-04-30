from datetime import datetime
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class Transfer:
    STATUS_PENDING = 'pending'
    STATUS_SHIPPED = 'shipped'
    STATUS_IN_TRANSIT = 'in_transit'
    STATUS_RECEIVED = 'received'
    STATUS_CANCELLED = 'cancelled'

    VALID_STATUSES = [STATUS_PENDING, STATUS_SHIPPED, STATUS_IN_TRANSIT, STATUS_RECEIVED, STATUS_CANCELLED]

    @staticmethod
    def create(from_warehouse_id, from_warehouse_name, to_warehouse_id, to_warehouse_name,
               product_id, product_code, quantity, unit_cost=0, operator_id=None, operator_name='',
               expected_date=None, remarks=''):
        db = get_db()
        transfer = {
            'from_warehouse_id': from_warehouse_id,
            'from_warehouse_name': from_warehouse_name,
            'to_warehouse_id': to_warehouse_id,
            'to_warehouse_name': to_warehouse_name,
            'product_id': str(product_id) if product_id else None,
            'product_code': product_code,
            'quantity': int(quantity),
            'unit_cost': float(unit_cost),
            'total_cost': float(quantity) * float(unit_cost),
            'status': Transfer.STATUS_PENDING,
            'operator_id': str(operator_id) if operator_id else None,
            'operator_name': operator_name,
            'expected_date': expected_date,
            'remarks': remarks,
            'shipped_at': None,
            'received_at': None,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow()
        }
        result = db.transfers.insert_one(transfer)
        transfer['_id'] = result.inserted_id
        return serialize_doc(transfer)

    @staticmethod
    def find_by_id(transfer_id):
        db = get_db()
        return db.transfers.find_one({'_id': transfer_id})

    @staticmethod
    def find_all(skip=0, limit=50, status=None, from_warehouse_id=None, to_warehouse_id=None,
                 product_code=None, start_date=None, end_date=None):
        db = get_db()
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

        transfers = list(db.transfers.find(query).sort('created_at', -1).skip(skip).limit(limit))
        return serialize_doc(transfers)

    @staticmethod
    def count(status=None, from_warehouse_id=None, to_warehouse_id=None, product_code=None):
        db = get_db()
        query = {}
        if status:
            query['status'] = status
        if from_warehouse_id:
            query['from_warehouse_id'] = from_warehouse_id
        if to_warehouse_id:
            query['to_warehouse_id'] = to_warehouse_id
        if product_code:
            query['product_code'] = product_code
        return db.transfers.count_documents(query)

    @staticmethod
    def update_status(transfer_id, new_status, additional_data=None):
        if new_status not in Transfer.VALID_STATUSES:
            raise ValueError(f'Invalid status: {new_status}')

        db = get_db()
        update_data = {
            'status': new_status,
            'updated_at': datetime.utcnow()
        }

        if new_status == Transfer.STATUS_SHIPPED:
            update_data['shipped_at'] = datetime.utcnow()
        elif new_status == Transfer.STATUS_RECEIVED:
            update_data['received_at'] = datetime.utcnow()

        if additional_data:
            update_data.update(additional_data)

        db.transfers.update_one({'_id': transfer_id}, {'$set': update_data})
        return Transfer.find_by_id(transfer_id)

    @staticmethod
    def cancel(transfer_id, reason=''):
        db = get_db()
        transfer = Transfer.find_by_id(transfer_id)
        if not transfer:
            raise ValueError('Transfer not found')

        if transfer['status'] == Transfer.STATUS_RECEIVED:
            raise ValueError('Cannot cancel a received transfer')

        if transfer['status'] == Transfer.STATUS_SHIPPED or transfer['status'] == Transfer.STATUS_IN_TRANSIT:
            raise ValueError('Cannot cancel a transfer that has been shipped. Please receive it first.')

        update_data = {
            'status': Transfer.STATUS_CANCELLED,
            'updated_at': datetime.utcnow(),
            'cancelled_reason': reason
        }
        db.transfers.update_one({'_id': transfer_id}, {'$set': update_data})
        return Transfer.find_by_id(transfer_id)
