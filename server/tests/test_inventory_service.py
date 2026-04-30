import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from unittest.mock import MagicMock, patch


class TestInventoryServiceRecordPurchase:
    @patch('app.services.inventory_service.InventoryLog')
    @patch('app.services.inventory_service.Inventory')
    @patch('app.services.inventory_service.Product')
    def test_record_purchase_success(self, mock_product, mock_inventory, mock_log):
        from app.services.inventory_service import InventoryService

        mock_product_instance = MagicMock()
        mock_product_instance.get.return_value = 'Test Product'
        mock_product_instance['_id'] = 'product_id_123'
        mock_product.find_by_code.return_value = mock_product_instance

        mock_inventory.update_stock.return_value = {'current_stock': 100}

        result = InventoryService.record_purchase(
            warehouse_id='WH001',
            warehouse_name='Warehouse 1',
            product_code='P001',
            quantity=50,
            unit_cost=10.0,
            expiry_date='2026-12-31',
            operator_name='admin',
            remarks='Test purchase'
        )

        assert result == {'current_stock': 100}
        mock_product.find_by_code.assert_called_once_with('P001')
        mock_inventory.update_stock.assert_called_once()
        mock_log.create.assert_called_once()

    @patch('app.services.inventory_service.Product')
    def test_record_purchase_product_not_found(self, mock_product):
        from app.services.inventory_service import InventoryService

        mock_product.find_by_code.return_value = None

        with pytest.raises(ValueError, match='Product not found'):
            InventoryService.record_purchase(
                warehouse_id='WH001',
                warehouse_name='Warehouse 1',
                product_code='INVALID',
                quantity=50,
                unit_cost=10.0
            )


class TestInventoryServiceRecordSale:
    @patch('app.services.inventory_service.InventoryLog')
    @patch('app.services.inventory_service.Inventory')
    @patch('app.services.inventory_service.Product')
    def test_record_sale_success(self, mock_product, mock_inventory, mock_log):
        from app.services.inventory_service import InventoryService

        mock_product_instance = MagicMock()
        mock_product_instance.get.return_value = 'Test Product'
        mock_product_instance['_id'] = 'product_id_123'
        mock_product.find_by_code.return_value = mock_product_instance

        mock_inventory.update_stock.return_value = {'current_stock': 50}

        result = InventoryService.record_sale(
            warehouse_id='WH001',
            warehouse_name='Warehouse 1',
            product_code='P001',
            quantity=10,
            unit_price=20.0,
            sale_type='retail',
            customer_name='Customer A',
            operator_name='admin'
        )

        assert result == {'current_stock': 50}
        mock_product.find_by_code.assert_called_once_with('P001')
        mock_log.create.assert_called_once()

    @patch('app.services.inventory_service.Product')
    def test_record_sale_product_not_found(self, mock_product):
        from app.services.inventory_service import InventoryService

        mock_product.find_by_code.return_value = None

        with pytest.raises(ValueError, match='Product not found'):
            InventoryService.record_sale(
                warehouse_id='WH001',
                warehouse_name='Warehouse 1',
                product_code='INVALID',
                quantity=10,
                unit_price=20.0
            )


class TestInventoryServiceRecordTransferOut:
    @patch('app.services.inventory_service.InventoryLog')
    @patch('app.services.inventory_service.Inventory')
    @patch('app.services.inventory_service.Product')
    def test_record_transfer_out_success(self, mock_product, mock_inventory, mock_log):
        from app.services.inventory_service import InventoryService

        mock_product_instance = MagicMock()
        mock_product_instance.get.return_value = 'Test Product'
        mock_product_instance['_id'] = 'product_id_123'
        mock_product.find_by_code.return_value = mock_product_instance

        mock_inventory.find_by_warehouse_product.return_value = {'current_stock': 100}
        mock_inventory.update_stock.return_value = {'current_stock': 50}

        InventoryService.record_transfer_out(
            warehouse_id='WH001',
            warehouse_name='Warehouse 1',
            product_code='P001',
            quantity=50,
            transfer_id='transfer_123',
            operator_name='admin',
            remarks='Test transfer out'
        )

        mock_product.find_by_code.assert_called_once_with('P001')
        assert mock_inventory.update_stock.call_count == 2
        mock_log.create.assert_called_once()

    @patch('app.services.inventory_service.Product')
    def test_record_transfer_out_insufficient_stock(self, mock_product):
        from app.services.inventory_service import InventoryService

        mock_product_instance = MagicMock()
        mock_product_instance['_id'] = 'product_id_123'
        mock_product.find_by_code.return_value = mock_product_instance
        mock_product_instance.get.return_value = 'Test Product'

        mock_inventory = MagicMock()
        mock_inventory.find_by_warehouse_product.return_value = {'current_stock': 10}

        with patch('app.services.inventory_service.Inventory', mock_inventory):
            with pytest.raises(ValueError, match='Insufficient stock for transfer'):
                InventoryService.record_transfer_out(
                    warehouse_id='WH001',
                    warehouse_name='Warehouse 1',
                    product_code='P001',
                    quantity=50,
                    transfer_id='transfer_123'
                )


class TestInventoryServiceRecordTransferIn:
    @patch('app.services.inventory_service.InventoryLog')
    @patch('app.services.inventory_service.Inventory')
    @patch('app.services.inventory_service.Product')
    def test_record_transfer_in_success(self, mock_product, mock_inventory, mock_log):
        from app.services.inventory_service import InventoryService

        mock_product_instance = MagicMock()
        mock_product_instance.get.return_value = 'Test Product'
        mock_product_instance['_id'] = 'product_id_123'
        mock_product.find_by_code.return_value = mock_product_instance

        mock_inventory.update_stock.return_value = {'current_stock': 150}

        InventoryService.record_transfer_in(
            warehouse_id='WH002',
            warehouse_name='Warehouse 2',
            product_code='P001',
            quantity=50,
            transfer_id='transfer_123',
            unit_cost=10.0,
            operator_name='admin',
            remarks='Test transfer in'
        )

        mock_product.find_by_code.assert_called_once_with('P001')
        mock_inventory.update_stock.assert_called_once()
        mock_log.create.assert_called_once()

    @patch('app.services.inventory_service.Product')
    def test_record_transfer_in_product_not_found(self, mock_product):
        from app.services.inventory_service import InventoryService

        mock_product.find_by_code.return_value = None

        with pytest.raises(ValueError, match='Product not found'):
            InventoryService.record_transfer_in(
                warehouse_id='WH002',
                warehouse_name='Warehouse 2',
                product_code='INVALID',
                quantity=50,
                transfer_id='transfer_123'
            )


class TestInventoryServiceGetInventoryStatus:
    @patch('app.services.inventory_service.get_db')
    @patch('app.services.inventory_service.Product')
    @patch('app.services.inventory_service.Inventory')
    def test_get_inventory_status_with_results(self, mock_inventory, mock_product, mock_get_db):
        from app.services.inventory_service import InventoryService
        from unittest.mock import MagicMock

        mock_db = MagicMock()
        mock_db.inventory.aggregate.return_value = [
            {'_id': 'inv1', 'product_id': 'p1', 'product_code': 'PROD001', 'current_stock': 100, 'product_name': 'Product 1', 'category': 'A', 'alcohol_content': 40, 'volume_ml': 500, 'shelf_life_days': 365, 'warehouse_id': 'WH001'},
            {'_id': 'inv2', 'product_id': 'p2', 'product_code': 'PROD002', 'current_stock': 50, 'product_name': 'Product 2', 'category': 'B', 'alcohol_content': 35, 'volume_ml': 700, 'shelf_life_days': 180, 'warehouse_id': 'WH001'}
        ]
        mock_get_db.return_value = mock_db

        result = InventoryService.get_inventory_status(warehouse_id='WH001', skip=0, limit=50)

        assert len(result) == 2
        assert result[0]['product_name'] == 'Product 1'
        assert result[1]['product_name'] == 'Product 2'

    @patch('app.services.inventory_service.get_db')
    @patch('app.services.inventory_service.Inventory')
    def test_get_inventory_status_empty(self, mock_inventory, mock_get_db):
        from app.services.inventory_service import InventoryService
        from unittest.mock import MagicMock

        mock_db = MagicMock()
        mock_db.inventory.aggregate.return_value = []
        mock_get_db.return_value = mock_db

        result = InventoryService.get_inventory_status(warehouse_id='WH999')

        assert result == []

    @patch('app.services.inventory_service.get_db')
    @patch('app.services.inventory_service.Product')
    @patch('app.services.inventory_service.Inventory')
    def test_get_inventory_status_low_stock_only(self, mock_inventory, mock_product, mock_get_db):
        from app.services.inventory_service import InventoryService
        from unittest.mock import MagicMock

        mock_db = MagicMock()
        mock_db.inventory.aggregate.return_value = [
            {'_id': 'inv1', 'product_id': 'p1', 'product_code': 'PROD001', 'current_stock': 5, 'product_name': 'Low Stock Product', 'category': 'A', 'alcohol_content': 40, 'volume_ml': 500, 'shelf_life_days': 365, 'warehouse_id': 'WH001'}
        ]
        mock_get_db.return_value = mock_db

        result = InventoryService.get_inventory_status(warehouse_id='WH001', low_stock_only=True)

        assert len(result) == 1


class TestInventoryServiceGetLowStockItems:
    @patch('app.services.inventory_service.Inventory')
    def test_get_low_stock_items_with_results(self, mock_inventory):
        from app.services.inventory_service import InventoryService

        mock_inventory.get_low_stock.return_value = [
            {'product_code': 'P001', 'current_stock': 5, 'low_stock_threshold': 20}
        ]

        result = InventoryService.get_low_stock_items(warehouse_id='WH001', limit=10)

        assert len(result) == 1
        assert result[0]['product_code'] == 'P001'
        mock_inventory.get_low_stock.assert_called_once_with(warehouse_id='WH001', limit=10)

    @patch('app.services.inventory_service.Inventory')
    def test_get_low_stock_items_empty(self, mock_inventory):
        from app.services.inventory_service import InventoryService

        mock_inventory.get_low_stock.return_value = []

        result = InventoryService.get_low_stock_items()

        assert result == []


if __name__ == '__main__':
    pytest.main([__file__, '-v'])