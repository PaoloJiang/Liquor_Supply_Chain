import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import MagicMock, patch


class TestTransferServiceCreateTransfer:
    @patch('app.services.transfer_service.Transfer')
    @patch('app.services.transfer_service.Warehouse')
    def test_create_transfer_success(self, mock_warehouse, mock_transfer):
        from app.services.transfer_service import TransferService

        mock_from_warehouse = MagicMock()
        mock_from_warehouse.get.return_value = 'From Warehouse'
        mock_to_warehouse = MagicMock()
        mock_to_warehouse.get.return_value = 'To Warehouse'

        mock_warehouse.find_by_id.side_effect = [mock_from_warehouse, mock_to_warehouse]

        mock_transfer_instance = MagicMock()
        mock_transfer.create.return_value = mock_transfer_instance

        result = TransferService.create_transfer(
            from_warehouse_id='WH001',
            to_warehouse_id='WH002',
            product_code='P001',
            quantity=50,
            unit_cost=10.0,
            operator_id='op1',
            operator_name='admin',
            expected_date='2026-04-15',
            remarks='Test transfer'
        )

        assert result == mock_transfer_instance
        mock_warehouse.find_by_id.assert_any_call('WH001')
        mock_warehouse.find_by_id.assert_any_call('WH002')
        mock_transfer.create.assert_called_once()

    @patch('app.services.transfer_service.Warehouse')
    def test_create_transfer_invalid_from_warehouse(self, mock_warehouse):
        from app.services.transfer_service import TransferService

        mock_warehouse.find_by_id.return_value = None

        with pytest.raises(ValueError, match='Source warehouse not found'):
            TransferService.create_transfer(
                from_warehouse_id='INVALID',
                to_warehouse_id='WH002',
                product_code='P001',
                quantity=50
            )

    @patch('app.services.transfer_service.Warehouse')
    def test_create_transfer_invalid_to_warehouse(self, mock_warehouse):
        from app.services.transfer_service import TransferService

        mock_from_warehouse = MagicMock()
        mock_from_warehouse.get.return_value = 'From Warehouse'
        mock_warehouse.find_by_id.side_effect = [mock_from_warehouse, None]

        with pytest.raises(ValueError, match='Destination warehouse not found'):
            TransferService.create_transfer(
                from_warehouse_id='WH001',
                to_warehouse_id='INVALID',
                product_code='P001',
                quantity=50
            )

    @patch('app.services.transfer_service.Warehouse')
    def test_create_transfer_same_warehouse(self, mock_warehouse):
        from app.services.transfer_service import TransferService

        mock_warehouse_instance = MagicMock()
        mock_warehouse_instance.get.return_value = 'Warehouse'
        mock_warehouse.find_by_id.return_value = mock_warehouse_instance

        with pytest.raises(ValueError, match='Source and destination warehouse cannot be the same'):
            TransferService.create_transfer(
                from_warehouse_id='WH001',
                to_warehouse_id='WH001',
                product_code='P001',
                quantity=50
            )


class TestTransferServiceShipTransfer:
    @patch('app.services.transfer_service.InventoryService')
    @patch('app.models.transfer.Transfer.find_by_id')
    @patch('app.models.transfer.Transfer.update_status')
    def test_ship_transfer_success(self, mock_update_status, mock_find_by_id, mock_inventory_service):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = {
            '_id': 'transfer_123',
            'from_warehouse_id': 'WH001',
            'from_warehouse_name': 'From Warehouse',
            'product_code': 'P001',
            'quantity': 50,
            'status': 'pending'
        }

        mock_updated_transfer = MagicMock()
        mock_update_status.return_value = mock_updated_transfer

        result = TransferService.ship_transfer('transfer_123', operator_name='admin')

        assert result == mock_updated_transfer
        mock_find_by_id.assert_called_once_with('transfer_123')
        mock_inventory_service.record_transfer_out.assert_called_once()
        mock_update_status.assert_called_once()

    @patch('app.models.transfer.Transfer.find_by_id')
    def test_ship_transfer_invalid_status(self, mock_find_by_id):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = {
            '_id': 'transfer_123',
            'status': 'shipped'
        }

        with pytest.raises(ValueError, match='Cannot ship transfer in status'):
            TransferService.ship_transfer('transfer_123')

    @patch('app.models.transfer.Transfer.find_by_id')
    def test_ship_transfer_not_found(self, mock_find_by_id):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = None

        with pytest.raises(ValueError, match='Transfer not found'):
            TransferService.ship_transfer('invalid_id')


class TestTransferServiceReceiveTransfer:
    @patch('app.services.transfer_service.InventoryService')
    @patch('app.models.transfer.Transfer.find_by_id')
    @patch('app.models.transfer.Transfer.update_status')
    def test_receive_transfer_success(self, mock_update_status, mock_find_by_id, mock_inventory_service):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = {
            '_id': 'transfer_123',
            'to_warehouse_id': 'WH002',
            'to_warehouse_name': 'To Warehouse',
            'product_code': 'P001',
            'quantity': 50,
            'unit_cost': 10.0,
            'status': 'shipped'
        }

        mock_updated_transfer = MagicMock()
        mock_update_status.return_value = mock_updated_transfer

        result = TransferService.receive_transfer('transfer_123', operator_name='admin')

        assert result == mock_updated_transfer
        mock_find_by_id.assert_called_once_with('transfer_123')
        mock_inventory_service.record_transfer_in.assert_called_once()
        mock_update_status.assert_called_once()

    @patch('app.models.transfer.Transfer.find_by_id')
    def test_receive_transfer_invalid_status(self, mock_find_by_id):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = {
            '_id': 'transfer_123',
            'status': 'pending'
        }

        with pytest.raises(ValueError, match='Cannot receive transfer in status'):
            TransferService.receive_transfer('transfer_123')

    @patch('app.models.transfer.Transfer.find_by_id')
    def test_receive_transfer_not_found(self, mock_find_by_id):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = None

        with pytest.raises(ValueError, match='Transfer not found'):
            TransferService.receive_transfer('invalid_id')


class TestTransferServiceCancelTransfer:
    @patch('app.models.transfer.Transfer.find_by_id')
    @patch('app.models.transfer.Transfer.cancel')
    def test_cancel_transfer_success(self, mock_cancel, mock_find_by_id):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = {
            '_id': 'transfer_123',
            'status': 'pending'
        }

        mock_cancelled_transfer = MagicMock()
        mock_cancel.return_value = mock_cancelled_transfer

        result = TransferService.cancel_transfer('transfer_123', reason='Test cancel', operator_name='admin')

        assert result == mock_cancelled_transfer
        mock_find_by_id.assert_called_once_with('transfer_123')
        mock_cancel.assert_called_once_with('transfer_123', reason='Test cancel')

    @patch('app.models.transfer.Transfer.find_by_id')
    def test_cancel_transfer_received_transfer(self, mock_find_by_id):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = {
            '_id': 'transfer_123',
            'status': 'received'
        }

        with pytest.raises(ValueError, match='Cannot cancel a received transfer'):
            TransferService.cancel_transfer('transfer_123')

    @patch('app.models.transfer.Transfer.find_by_id')
    def test_cancel_transfer_shipped_transfer(self, mock_find_by_id):
        from app.services.transfer_service import TransferService

        mock_find_by_id.return_value = {
            '_id': 'transfer_123',
            'status': 'shipped'
        }

        with pytest.raises(ValueError, match='Cannot cancel a shipped transfer'):
            TransferService.cancel_transfer('transfer_123')

    @patch('app.services.transfer_service.Transfer')
    def test_cancel_transfer_not_found(self, mock_transfer):
        from app.services.transfer_service import TransferService

        mock_transfer.find_by_id.return_value = None

        with pytest.raises(ValueError, match='Transfer not found'):
            TransferService.cancel_transfer('invalid_id')


class TestTransferServiceGetTransferList:
    @patch('app.services.transfer_service.Transfer')
    def test_get_transfer_list_with_results(self, mock_transfer):
        from app.services.transfer_service import TransferService

        mock_transfers = [
            {'_id': 't1', 'status': 'pending'},
            {'_id': 't2', 'status': 'shipped'}
        ]
        mock_transfer.find_all.return_value = mock_transfers
        mock_transfer.count.return_value = 2

        result = TransferService.get_transfer_list(skip=0, limit=50, status='pending', from_warehouse_id='WH001')

        assert result['total'] == 2
        assert len(result['transfers']) == 2
        mock_transfer.find_all.assert_called_once()
        mock_transfer.count.assert_called_once()

    @patch('app.services.transfer_service.Transfer')
    def test_get_transfer_list_empty(self, mock_transfer):
        from app.services.transfer_service import TransferService

        mock_transfer.find_all.return_value = []
        mock_transfer.count.return_value = 0

        result = TransferService.get_transfer_list()

        assert result['total'] == 0
        assert result['transfers'] == []

    @patch('app.services.transfer_service.Transfer')
    def test_get_transfer_list_with_filters(self, mock_transfer):
        from app.services.transfer_service import TransferService

        mock_transfers = [{'_id': 't1', 'status': 'shipped'}]
        mock_transfer.find_all.return_value = mock_transfers
        mock_transfer.count.return_value = 1

        result = TransferService.get_transfer_list(
            skip=0,
            limit=10,
            status='shipped',
            from_warehouse_id='WH001',
            to_warehouse_id='WH002',
            product_code='P001'
        )

        assert result['total'] == 1
        mock_transfer.find_all.assert_called_once_with(
            skip=0, limit=10, status='shipped',
            from_warehouse_id='WH001', to_warehouse_id='WH002', product_code='P001'
        )
        mock_transfer.count.assert_called_once_with(
            status='shipped',
            from_warehouse_id='WH001',
            to_warehouse_id='WH002',
            product_code='P001'
        )


class TestTransferServiceGetTransferById:
    @patch('app.services.transfer_service.Transfer')
    def test_get_transfer_by_id_success(self, mock_transfer):
        from app.services.transfer_service import TransferService

        mock_transfer_instance = MagicMock()
        mock_transfer_instance['_id'] = 'transfer_123'
        mock_transfer.find_by_id.return_value = mock_transfer_instance

        result = TransferService.get_transfer_by_id('transfer_123')

        assert result == mock_transfer_instance
        mock_transfer.find_by_id.assert_called_once_with('transfer_123')

    @patch('app.services.transfer_service.Transfer')
    def test_get_transfer_by_id_not_found(self, mock_transfer):
        from app.services.transfer_service import TransferService

        mock_transfer.find_by_id.return_value = None

        result = TransferService.get_transfer_by_id('invalid_id')

        assert result is None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])