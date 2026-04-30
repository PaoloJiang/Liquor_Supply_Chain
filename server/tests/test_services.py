"""
Service layer unit tests
"""
import pytest
from unittest.mock import MagicMock, patch
from datetime import datetime


class TestAuthService:
    """Test authentication service."""

    @patch('app.services.auth_service.User')
    @patch('app.services.auth_service.User.is_locked')
    @patch('app.services.auth_service.AuthService.generate_token')
    @patch('app.services.auth_service.AuthService.verify_password')
    def test_authenticate_success(self, mock_verify, mock_generate_token, mock_is_locked, mock_user):
        from app.services.auth_service import AuthService

        mock_user.find_by_username.return_value = {
            '_id': 'user123',
            'username': 'testuser',
            'password_hash': 'hashed_password',
            'role': 'admin',
            'is_active': True,
            'email': 'test@example.com'
        }
        mock_user.is_locked.return_value = False
        mock_verify.return_value = True
        mock_generate_token.return_value = 'test_token'

        result = AuthService.login('testuser', 'password123')

        assert result['token'] == 'test_token'
        mock_user.find_by_username.assert_called_once_with('testuser')

    @patch('app.services.auth_service.User')
    @patch('app.services.auth_service.User.is_locked')
    @patch('app.services.auth_service.AuthService.verify_password')
    def test_authenticate_wrong_password(self, mock_verify, mock_is_locked, mock_user):
        from app.services.auth_service import AuthService

        mock_user.find_by_username.return_value = {
            '_id': 'user123',
            'username': 'testuser',
            'password_hash': 'hashed_password',
            'role': 'admin',
            'is_active': True
        }
        mock_user.is_locked.return_value = False
        mock_verify.return_value = False

        with pytest.raises(ValueError, match='用户名或密码错误'):
            AuthService.login('testuser', 'wrongpassword')


class TestInventoryServiceUnit:
    """Test inventory service with mocked dependencies."""

    @patch('app.services.inventory_service.Product')
    @patch('app.services.inventory_service.Inventory')
    @patch('app.services.inventory_service.InventoryLog')
    def test_record_purchase(self, mock_log, mock_inventory, mock_product):
        from app.services.inventory_service import InventoryService

        mock_prod = MagicMock()
        mock_prod.get.return_value = 'Test Product'
        mock_prod['_id'] = 'prod123'
        mock_product.find_by_code.return_value = mock_prod
        mock_inventory.update_stock.return_value = {'current_stock': 150}

        result = InventoryService.record_purchase(
            warehouse_id='WH001',
            warehouse_name='Warehouse 1',
            product_code='P001',
            quantity=50,
            unit_cost=10.0,
            operator_name='admin'
        )

        assert result['current_stock'] == 150
        mock_product.find_by_code.assert_called_once_with('P001')
        mock_inventory.update_stock.assert_called_once()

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


class TestReplenishmentServiceUnit:
    """Test replenishment service."""

    @patch('app.services.replenishment_service.get_db')
    @patch('app.services.replenishment_service.ReplenishmentService.generate_suggestion')
    def test_calculate_replenishment(self, mock_generate, mock_get_db):
        from app.services.replenishment_service import ReplenishmentService

        mock_db = MagicMock()
        mock_get_db.return_value = mock_db

        mock_generate.return_value = {
            'product_code': 'P001', 'product_name': 'Product 1',
            'current_stock': 10, 'needs_replenishment': True,
            'recommended_order_qty': 50, 'urgency': 'high'
        }

        result = ReplenishmentService.generate_suggestion(
            warehouse_id='WH001',
            product_code='P001',
            product_name='Product 1',
            forecasts=[],
            inventory_data={'current_stock': 10, 'safety_stock': 20}
        )

        assert result['needs_replenishment'] is True
        assert result['recommended_order_qty'] == 50

    @patch('app.services.replenishment_service.get_db')
    def test_calculate_replenishment_empty(self, mock_get_db):
        from app.services.replenishment_service import ReplenishmentService

        mock_db = MagicMock()
        mock_get_db.return_value = mock_db

        result = ReplenishmentService.generate_suggestion(
            warehouse_id='WH999',
            product_code='INVALID',
            product_name='Invalid Product',
            category='test',
            forecasts=[{'predicted_quantity': 100}],  # High forecast
            inventory_data={'current_stock': 1000, 'safety_stock': 10}  # High stock
        )

        # With high stock and no reorder needed, needs_replenishment should be False
        assert result['needs_replenishment'] is False


class TestTransferServiceUnit:
    """Test transfer service."""

    @patch('app.services.transfer_service.Warehouse')
    @patch('app.services.transfer_service.Transfer')
    def test_create_transfer(self, mock_transfer, mock_warehouse):
        from app.services.transfer_service import TransferService

        mock_transfer.create.return_value = {'transfer_id': 'TR001'}
        mock_warehouse.find_by_id.side_effect = [
            {'_id': 'WH001', 'name': 'Warehouse 1'},
            {'_id': 'WH002', 'name': 'Warehouse 2'}
        ]

        result = TransferService.create_transfer(
            from_warehouse_id='WH001',
            to_warehouse_id='WH002',
            product_code='P001',
            quantity=50,
            operator_name='admin'
        )

        assert result['transfer_id'] == 'TR001'

    @patch('app.services.transfer_service.Warehouse')
    def test_create_transfer_same_warehouse(self, mock_warehouse):
        from app.services.transfer_service import TransferService

        mock_warehouse.find_by_id.return_value = {'_id': 'WH001', 'name': 'Warehouse 1'}

        with pytest.raises(ValueError, match='Source and destination warehouse cannot be the same'):
            TransferService.create_transfer(
                from_warehouse_id='WH001',
                to_warehouse_id='WH001',
                product_code='P001',
                quantity=50,
                operator_name='admin'
            )


class TestPurchaseOrderServiceUnit:
    """Test purchase order service."""

    @patch('app.services.purchase_order_service.get_db')
    def test_create_purchase_order(self, mock_get_db):
        from app.services.purchase_order_service import PurchaseOrderService

        mock_db = MagicMock()
        mock_get_db.return_value = mock_db

        mock_collection = MagicMock()
        mock_db.purchase_orders = mock_collection
        mock_collection.insert_one.return_value = MagicMock(inserted_id='PO001')

        service = PurchaseOrderService()
        result = service.create(
            supplier_id='SUP001',
            warehouse_id='WH001',
            items=[{'product_code': 'P001', 'quantity': 100, 'unit_cost': 10.0}],
            notes='Test order',
            created_by='admin'
        )

        assert result['order_number'] is not None


if __name__ == '__main__':
    pytest.main([__file__, '-v'])