import pytest
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch


class TestInventoryCalculations:
    def test_calculate_adu_normal(self):
        from app.services.replenishment_service import ReplenishmentService

        forecasts = [
            {'predicted_quantity': 10},
            {'predicted_quantity': 12},
            {'predicted_quantity': 8}
        ]
        adu = ReplenishmentService.calculate_adu(forecasts)
        assert adu == 10.0

    def test_calculate_adu_empty(self):
        from app.services.replenishment_service import ReplenishmentService

        adu = ReplenishmentService.calculate_adu([])
        assert adu == 0.0

    def test_calculate_safety_stock(self):
        from app.services.replenishment_service import ReplenishmentService

        safety = ReplenishmentService.calculate_safety_stock(10.0, 3)
        assert safety == 30.0

    def test_calculate_rop(self):
        from app.services.replenishment_service import ReplenishmentService

        rop = ReplenishmentService.calculate_rop(10.0, 7, 30.0, 3)
        assert rop == 100.0

    def test_calculate_rop_without_safety_stock(self):
        from app.services.replenishment_service import ReplenishmentService

        rop = ReplenishmentService.calculate_rop(10.0, 7, None, 3)
        assert rop == 100.0

    def test_calculate_recommended_order_needed(self):
        from app.services.replenishment_service import ReplenishmentService

        recommended = ReplenishmentService.calculate_recommended_order(
            current_stock=50,
            in_transit_stock=0,
            reorder_point=100,
            avg_daily_usage=20,
            order_cycle_days=7
        )
        assert recommended > 0

    def test_calculate_recommended_order_not_needed(self):
        from app.services.replenishment_service import ReplenishmentService

        recommended = ReplenishmentService.calculate_recommended_order(
            current_stock=200,
            in_transit_stock=50,
            reorder_point=100,
            avg_daily_usage=20,
            order_cycle_days=7
        )
        assert recommended == 0

    def test_determine_urgency_critical(self):
        from app.services.replenishment_service import ReplenishmentService

        urgency = ReplenishmentService.determine_urgency(0, 30, 100)
        assert urgency == 'critical'

    def test_determine_urgency_high(self):
        from app.services.replenishment_service import ReplenishmentService

        urgency = ReplenishmentService.determine_urgency(20, 30, 100)
        assert urgency == 'high'

    def test_determine_urgency_normal(self):
        from app.services.replenishment_service import ReplenishmentService

        urgency = ReplenishmentService.determine_urgency(60, 30, 100)
        assert urgency == 'normal'

    def test_determine_urgency_low(self):
        from app.services.replenishment_service import ReplenishmentService

        urgency = ReplenishmentService.determine_urgency(150, 30, 100)
        assert urgency == 'low'


class TestBaselineMetrics:
    def test_calculate_mae(self):
        from app.services.baseline_service import BaselineService

        mae = BaselineService.calculate_mae([10, 20, 30], [12, 18, 28])
        assert mae == 2.0

    def test_calculate_rmse(self):
        from app.services.baseline_service import BaselineService

        rmse = BaselineService.calculate_rmse([10, 20, 30], [12, 18, 28])
        assert rmse > 0

    def test_calculate_mape(self):
        from app.services.baseline_service import BaselineService

        mape = BaselineService.calculate_mape([10, 20, 30], [12, 18, 28])
        assert mape > 0

    def test_calculate_smape(self):
        from app.services.baseline_service import BaselineService

        smape = BaselineService.calculate_smape([10, 20, 30], [12, 18, 28])
        assert smape > 0

    def test_calculate_mape_zero_actual(self):
        from app.services.baseline_service import BaselineService

        mape = BaselineService.calculate_mape([0, 0, 0], [10, 20, 30])
        assert mape == 0.0

    def test_calculate_mae_empty(self):
        from app.services.baseline_service import BaselineService

        mae = BaselineService.calculate_mae([], [])
        assert mae == 0.0

    def test_calculate_ma_normal(self):
        from app.services.baseline_service import BaselineService

        ma = BaselineService.calculate_ma([10, 20, 30, 40, 50], window=3)
        assert ma == 40.0

    def test_calculate_ma_short_data(self):
        from app.services.baseline_service import BaselineService

        ma = BaselineService.calculate_ma([10, 20], window=7)
        assert ma == 15.0

    def test_calculate_wma(self):
        from app.services.baseline_service import BaselineService

        wma = BaselineService.calculate_wma([10, 20, 30, 40, 50], window=3)
        assert wma > 0


class TestPurchaseOrderModel:
    def test_create_purchase_order(self):
        from app.models.purchase_order import PurchaseOrder

        items = [
            {'product_code': 'P001', 'quantity': 100, 'unit_price': 10.0},
            {'product_code': 'P002', 'quantity': 50, 'unit_price': 20.0}
        ]

        order = PurchaseOrder.create(
            supplier_id='S001',
            warehouse_id='WH001',
            items=items,
            notes='Test order',
            created_by='admin'
        )

        assert order['supplier_id'] == 'S001'
        assert order['warehouse_id'] == 'WH001'
        assert order['total_quantity'] == 150
        assert order['total_amount'] == 2000.0
        assert order['status'] == 'draft'
        assert 'PO-' in order['order_number']

    def test_validate_status_transition_valid(self):
        from app.models.purchase_order import PurchaseOrder

        assert PurchaseOrder.validate_status_transition('draft', 'confirmed') == True
        assert PurchaseOrder.validate_status_transition('confirmed', 'partial') == True
        assert PurchaseOrder.validate_status_transition('partial', 'received') == True

    def test_validate_status_transition_invalid(self):
        from app.models.purchase_order import PurchaseOrder

        assert PurchaseOrder.validate_status_transition('received', 'draft') == False
        assert PurchaseOrder.validate_status_transition('cancelled', 'confirmed') == False

    def test_can_edit(self):
        from app.models.purchase_order import PurchaseOrder

        assert PurchaseOrder.can_edit('draft') == True
        assert PurchaseOrder.can_edit('confirmed') == False
        assert PurchaseOrder.can_edit('received') == False

    def test_can_cancel(self):
        from app.models.purchase_order import PurchaseOrder

        assert PurchaseOrder.can_cancel('draft') == True
        assert PurchaseOrder.can_cancel('confirmed') == True
        assert PurchaseOrder.can_cancel('received') == False

    def test_can_receive(self):
        from app.models.purchase_order import PurchaseOrder

        assert PurchaseOrder.can_receive('confirmed') == True
        assert PurchaseOrder.can_receive('partial') == True
        assert PurchaseOrder.can_receive('draft') == False


class TestSystemConfig:
    def test_default_config(self):
        from app.models.config import SystemConfig

        defaults = SystemConfig.get_all_defaults()
        assert 'near_expiry_days' in defaults
        assert 'safety_stock_days' in defaults
        assert defaults['near_expiry_days'] == 30

    def test_get_default(self):
        from app.models.config import SystemConfig

        value = SystemConfig.get_default('near_expiry_days')
        assert value == 30

        value = SystemConfig.get_default('nonexistent', 'default_value')
        assert value == 'default_value'


class TestReplenishmentSuggestion:
    def test_generate_suggestion(self):
        from app.services.replenishment_service import ReplenishmentService

        forecasts = [
            {'date': '2026-04-01', 'predicted_quantity': 10},
            {'date': '2026-04-02', 'predicted_quantity': 12},
            {'date': '2026-04-03', 'predicted_quantity': 8}
        ]

        inventory_data = {
            'current_stock': 50,
            'in_transit_stock': 10,
            'safety_stock': 30,
            'reorder_point': 100
        }

        suggestion = ReplenishmentService.generate_suggestion(
            warehouse_id='WH001',
            product_code='P001',
            product_name='Test Product',
            category='Test',
            forecasts=forecasts,
            inventory_data=inventory_data,
            lead_time_days=7,
            safety_stock_days=3,
            order_cycle_days=7
        )

        assert suggestion['warehouse_id'] == 'WH001'
        assert suggestion['product_code'] == 'P001'
        assert suggestion['avg_daily_usage'] > 0
        assert suggestion['needs_replenishment'] == True
        assert 'urgency' in suggestion


if __name__ == '__main__':
    pytest.main([__file__, '-v'])
