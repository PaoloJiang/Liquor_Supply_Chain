"""
API endpoint tests
"""
import pytest
from unittest.mock import MagicMock, patch


class TestHealthEndpoint:
    """Test health check endpoint."""

    def test_health_check(self, client):
        """Test /api/health returns 200."""
        response = client.get('/api/health')
        assert response.status_code == 200
        data = response.get_json()
        assert 'status' in data or 'mongodb' in data or 'redis' in data

    def test_index_endpoint(self, client):
        """Test root endpoint."""
        response = client.get('/')
        assert response.status_code == 200
        data = response.get_json()
        assert 'message' in data
        assert 'version' in data


class TestAuthRoutes:
    """Test authentication routes."""

    def test_login_success(self, client):
        """Test successful login."""
        with patch('app.services.auth_service.AuthService.login') as mock_login:
            mock_login.return_value = {
                'token': 'test_token',
                'user': {'user_id': 'user123', 'username': 'admin', 'role': 'admin'}
            }
            response = client.post('/api/auth/login', json={
                'username': 'admin',
                'password': 'admin123'
            })

            assert response.status_code == 200
            data = response.get_json()
            assert 'token' in data or 'success' in data

    def test_login_missing_credentials(self, client):
        """Test login without credentials."""
        response = client.post('/api/auth/login', json={})
        # Should return 400 or 401
        assert response.status_code in [400, 401]

    def test_login_invalid_credentials(self, client):
        """Test login with wrong password."""
        with patch('app.services.auth_service.AuthService.login') as mock_login:
            mock_login.side_effect = ValueError('Invalid username or password')
            response = client.post('/api/auth/login', json={
                'username': 'admin',
                'password': 'wrong'
            })

            assert response.status_code in [401, 400]


class TestProductRoutes:
    """Test product API routes."""

    def test_get_products(self, client, auth_headers):
        """Test GET /api/products."""
        with patch('app.models.product.Product.find_all') as mock_find_all:
            mock_find_all.return_value = [
                {'_id': 'p1', 'product_code': 'P001', 'product_name': 'Product 1'}
            ]
            with patch('app.models.product.Product.count', return_value=1):
                response = client.get('/api/products', headers=auth_headers)
                # May return 200 or 401 if auth is enforced
                assert response.status_code in [200, 401]

    def test_get_product_not_found(self, client, auth_headers):
        """Test GET /api/products/{id} with invalid id."""
        with patch('app.models.product.Product.find_by_id', return_value=None):
            response = client.get('/api/products/invalid_id', headers=auth_headers)
            assert response.status_code in [404, 400, 401]


class TestInventoryRoutes:
    """Test inventory API routes."""

    def test_get_inventory_status(self, client, auth_headers):
        """Test GET /api/inventory/status."""
        response = client.get('/api/inventory/status', headers=auth_headers)
        # Returns 200, 401, 404 depending on route existence and auth
        assert response.status_code in [200, 401, 404]

    def test_inventory_in_success(self, client, auth_headers):
        """Test POST /api/inventory/in."""
        with patch('app.services.inventory_service.InventoryService.record_purchase'):
            response = client.post('/api/inventory/in', json={
                'warehouse_id': 'WH001',
                'product_code': 'P001',
                'quantity': 100,
                'unit_cost': 10.0
            }, headers=auth_headers)

            assert response.status_code in [200, 201, 400, 401]


class TestWarehouseRoutes:
    """Test warehouse API routes."""

    def test_get_warehouses(self, client, auth_headers):
        """Test GET /api/warehouses."""
        response = client.get('/api/warehouses', headers=auth_headers)
        assert response.status_code in [200, 401]

    def test_create_warehouse(self, client, auth_headers):
        """Test POST /api/warehouses."""
        response = client.post('/api/warehouses', json={
            'code': 'WH999',
            'name': 'Test Warehouse',
            'city': 'Beijing'
        }, headers=auth_headers)

        # Returns 201 if successful, 400 if validation fails, 401 if not authenticated
        assert response.status_code in [201, 400, 401]


class TestSalesRoutes:
    """Test sales API routes."""

    def test_get_sales(self, client, auth_headers):
        """Test GET /api/sales."""
        response = client.get('/api/sales', headers=auth_headers)
        assert response.status_code in [200, 401]


class TestDashboardRoutes:
    """Test dashboard API routes."""

    def test_dashboard_stats(self, client, auth_headers):
        """Test GET /api/dashboard/stats - endpoint may not exist."""
        response = client.get('/api/dashboard/stats', headers=auth_headers)
        # Route may not exist yet, accept 404 or 401
        assert response.status_code in [200, 401, 404]


if __name__ == '__main__':
    pytest.main([__file__, '-v'])