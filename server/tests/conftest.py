"""
Pytest configuration and fixtures - no pytest-flask dependency
"""
import os
import sys
import pytest
from unittest.mock import MagicMock, patch

# Set test environment before imports
os.environ['TESTING'] = 'true'
os.environ['SECRET_KEY'] = 'test-secret-key-for-testing-only'
os.environ['MONGO_URI'] = 'mongodb://localhost:27017/liquor_supply_chain_test'
os.environ['REDIS_ENABLED'] = 'false'
os.environ['DEBUG'] = 'true'

# Ensure app path is available
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))


@pytest.fixture(scope='session')
def app():
    """Create test Flask app without pytest-flask."""
    from app import create_app
    application = create_app()
    application.config['TESTING'] = True
    yield application


@pytest.fixture(scope='session')
def client(app):
    """Create test client."""
    return app.test_client()


@pytest.fixture
def auth_headers():
    """Generate valid auth token for testing."""
    import jwt
    from datetime import datetime, timedelta
    from app.config import Config

    payload = {
        'user_id': 'test_user_id',
        'username': 'test_user',
        'role': 'admin',
        'exp': datetime.utcnow() + timedelta(hours=24)
    }
    token = jwt.encode(payload, Config.SECRET_KEY, algorithm=Config.ALGORITHM)
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def sample_product():
    """Sample product data for tests."""
    return {
        'product_code': 'TEST001',
        'product_name': '测试白酒',
        'category': '白酒',
        'brand': '测试品牌',
        'spec': '500ml',
        'unit': '瓶',
        'price': 199.00,
        'cost': 99.00,
        'stock': 100
    }


@pytest.fixture
def sample_warehouse():
    """Sample warehouse data for tests."""
    return {
        'code': 'WH001',
        'name': '测试仓库',
        'city': '北京',
        'address': '北京市朝阳区测试路1号',
        'manager': '张三',
        'phone': '13800138000',
        'capacity': 1000
    }


@pytest.fixture
def mock_db():
    """Mock MongoDB for isolated tests."""
    mock = MagicMock()
    yield mock