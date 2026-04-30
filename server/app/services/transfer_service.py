from datetime import datetime
from app.models.transfer import Transfer
from app.models.warehouse import Warehouse
from app.services.inventory_service import InventoryService

class TransferService:
    @staticmethod
    def create_transfer(from_warehouse_id, to_warehouse_id, product_code, quantity, unit_cost=0, operator_id=None, operator_name='', expected_date=None, remarks=''):
        from_warehouse = Warehouse.find_by_id(from_warehouse_id)
        if not from_warehouse:
            raise ValueError('Source warehouse not found')

        to_warehouse = Warehouse.find_by_id(to_warehouse_id)
        if not to_warehouse:
            raise ValueError('Destination warehouse not found')

        if from_warehouse_id == to_warehouse_id:
            raise ValueError('Source and destination warehouse cannot be the same')

        transfer = Transfer.create(
            from_warehouse_id=from_warehouse_id,
            from_warehouse_name=from_warehouse.get('name', ''),
            to_warehouse_id=to_warehouse_id,
            to_warehouse_name=to_warehouse.get('name', ''),
            product_code=product_code,
            quantity=quantity,
            unit_cost=unit_cost,
            operator_id=operator_id,
            operator_name=operator_name,
            expected_date=expected_date,
            remarks=remarks
        )

        return transfer

    @staticmethod
    def ship_transfer(transfer_id, operator_name=''):
        transfer = Transfer.find_by_id(transfer_id)
        if not transfer:
            raise ValueError('Transfer not found')

        if transfer['status'] != Transfer.STATUS_PENDING:
            raise ValueError(f'Cannot ship transfer in status: {transfer["status"]}')

        InventoryService.record_transfer_out(
            warehouse_id=transfer['from_warehouse_id'],
            warehouse_name=transfer['from_warehouse_name'],
            product_code=transfer['product_code'],
            quantity=transfer['quantity'],
            transfer_id=transfer['_id'],
            operator_name=operator_name,
            remarks=f'Shipping transfer'
        )

        updated = Transfer.update_status(
            transfer_id=transfer['_id'],
            new_status=Transfer.STATUS_SHIPPED
        )

        return updated

    @staticmethod
    def receive_transfer(transfer_id, operator_name=''):
        transfer = Transfer.find_by_id(transfer_id)
        if not transfer:
            raise ValueError('Transfer not found')

        if transfer['status'] != Transfer.STATUS_SHIPPED and transfer['status'] != Transfer.STATUS_IN_TRANSIT:
            raise ValueError(f'Cannot receive transfer in status: {transfer["status"]}')

        InventoryService.record_transfer_in(
            warehouse_id=transfer['to_warehouse_id'],
            warehouse_name=transfer['to_warehouse_name'],
            product_code=transfer['product_code'],
            quantity=transfer['quantity'],
            transfer_id=transfer['_id'],
            unit_cost=transfer.get('unit_cost', 0),
            operator_name=operator_name,
            remarks=f'Receiving transfer'
        )

        updated = Transfer.update_status(
            transfer_id=transfer['_id'],
            new_status=Transfer.STATUS_RECEIVED
        )

        return updated

    @staticmethod
    def cancel_transfer(transfer_id, reason='', operator_name=''):
        transfer = Transfer.find_by_id(transfer_id)
        if not transfer:
            raise ValueError('Transfer not found')

        if transfer['status'] == Transfer.STATUS_RECEIVED:
            raise ValueError('Cannot cancel a received transfer')

        if transfer['status'] == Transfer.STATUS_SHIPPED or transfer['status'] == Transfer.STATUS_IN_TRANSIT:
            raise ValueError('Cannot cancel a shipped transfer. Please receive it first.')

        updated = Transfer.cancel(transfer_id, reason=reason)
        return updated

    @staticmethod
    def get_transfer_list(skip=0, limit=50, status=None, from_warehouse_id=None, to_warehouse_id=None, product_code=None):
        transfers = Transfer.find_all(
            skip=skip,
            limit=limit,
            status=status,
            from_warehouse_id=from_warehouse_id,
            to_warehouse_id=to_warehouse_id,
            product_code=product_code
        )
        total = Transfer.count(
            status=status,
            from_warehouse_id=from_warehouse_id,
            to_warehouse_id=to_warehouse_id,
            product_code=product_code
        )
        return {'transfers': transfers, 'total': total}

    @staticmethod
    def get_transfer_by_id(transfer_id):
        return Transfer.find_by_id(transfer_id)
