from .auth import auth_bp
from .users import users_bp
from .products import products_bp
from .inventory import inventory_bp
from .sales import sales_bp
from .forecasts import forecasts_bp
from .suppliers import suppliers_bp
from .customers import customers_bp
from .activity_logs import activity_logs_bp
from .data import data_bp
from .warehouse import warehouse_bp
from .transfer import transfer_bp
from .ml import ml_bp
from .dashboard import dashboard_bp

__all__ = [
    'auth_bp', 'users_bp', 'products_bp', 'inventory_bp',
    'sales_bp', 'forecasts_bp', 'suppliers_bp', 'customers_bp',
    'activity_logs_bp', 'data_bp', 'warehouse_bp', 'transfer_bp', 'ml_bp',
    'dashboard_bp'
]
