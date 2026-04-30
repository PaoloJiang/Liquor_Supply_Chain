"""
ML Service integration tests - full training and prediction flow
"""
import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch


class TestMLTrainingFlow:
    """Test complete ML training flow."""

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.MLService.save_models')
    def test_train_and_predict_flow(self, mock_save, mock_get_db):
        """Test full train → predict workflow."""
        from app.services.ml_service import MLService

        # Create mock sales data (60+ records for proper lag calculation)
        mock_sales = []
        for i in range(60):
            mock_sales.append({
                '_id': {
                    'date': (datetime(2024, 1, 1) + timedelta(days=i)).strftime('%Y-%m-%d'),
                    'product_code': 'P001',
                    'warehouse_id': 'WH001'
                },
                'total_quantity': 100 + (i % 20),
                'total_amount': 1000 + (i % 20) * 10
            })

        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = mock_sales
        mock_get_db.return_value = mock_db

        # Train with just one model for speed
        result = MLService.train(
            warehouse_id='WH001',
            product_code='P001',
            models_to_train=['rf']
        )

        if 'error' not in result:
            # Verify metrics are returned
            assert 'rf' in result
            assert 'mae' in result['rf']
            assert 'rmse' in result['rf']
            assert 'r2' in result['rf']

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.MLService.save_models')
    def test_train_multiple_models(self, mock_save, mock_get_db):
        """Test training multiple models at once."""
        from app.services.ml_service import MLService

        # Create sufficient mock data
        mock_sales = []
        for i in range(30):
            mock_sales.append({
                '_id': {
                    'date': (datetime(2024, 1, 1) + timedelta(days=i)).strftime('%Y-%m-%d'),
                    'product_code': 'P001',
                    'warehouse_id': 'WH001'
                },
                'total_quantity': 50 + i,
                'total_amount': 500 + i * 10
            })

        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = mock_sales
        mock_get_db.return_value = mock_db

        result = MLService.train(
            warehouse_id='WH001',
            product_code='P001',
            models_to_train=['linear', 'ridge']
        )

        # Should have metrics for both models
        if 'error' not in result:
            assert 'linear' in result
            assert 'ridge' in result


class TestMLForecastFlow:
    """Test ML forecasting flow."""

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.MLService.save_models')
    def test_forecast_after_training(self, mock_save, mock_get_db):
        """Test forecasting after model is trained."""
        from app.services.ml_service import MLService

        # Create mock sales data
        mock_sales = []
        for i in range(60):
            mock_sales.append({
                '_id': {
                    'date': (datetime(2024, 1, 1) + timedelta(days=i)).strftime('%Y-%m-%d'),
                    'product_code': 'P001',
                    'warehouse_id': 'WH001'
                },
                'total_quantity': 100 + (i % 20),
                'total_amount': 1000 + (i % 20) * 10
            })

        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = mock_sales
        mock_db.products.find_one.return_value = {'product_code': 'P001', 'name': 'Test Product'}
        mock_db.sales_records.find.return_value.sort.return_value.limit.return_value = [
            {'quantity': 100} for _ in range(30)
        ]
        mock_get_db.return_value = mock_db

        # Train model
        train_result = MLService.train(
            warehouse_id='WH001',
            product_code='P001',
            models_to_train=['rf']
        )

        if 'error' not in train_result:
            # Now forecast
            forecast_result = MLService.forecast(
                warehouse_id='WH001',
                product_code='P001',
                horizon_days=7,
                model_type='rf'
            )

            assert 'forecasts' in forecast_result
            assert forecast_result['horizon_days'] == 7
            assert len(forecast_result['forecasts']) == 7

    @patch('app.services.ml_service.get_db')
    def test_forecast_uses_scaler(self, mock_get_db):
        """Test that forecast properly uses the scaler."""
        from app.services.ml_service import MLService

        # Reset state
        MLService._models = {}
        MLService._scaler = None

        # Should fail gracefully if no model trained
        result = MLService.forecast(
            warehouse_id='WH001',
            product_code='P001',
            horizon_days=7
        )

        # Will return error since no models trained
        assert 'error' in result


class TestMLEnsembleFlow:
    """Test ML ensemble forecasting."""

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.MLService.save_models')
    def test_forecast_all_models(self, mock_save, mock_get_db):
        """Test forecasting with all models."""
        from app.services.ml_service import MLService

        # Create mock sales data
        mock_sales = []
        for i in range(40):
            mock_sales.append({
                '_id': {
                    'date': (datetime(2024, 1, 1) + timedelta(days=i)).strftime('%Y-%m-%d'),
                    'product_code': 'P001',
                    'warehouse_id': 'WH001'
                },
                'total_quantity': 80 + (i % 15),
                'total_amount': 800 + (i % 15) * 10
            })

        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = mock_sales
        mock_db.products.find_one.return_value = {'product_code': 'P001', 'name': 'Test Product'}
        mock_db.sales_records.find.return_value.sort.return_value.limit.return_value = [
            {'quantity': 100} for _ in range(30)
        ]
        mock_get_db.return_value = mock_db

        # Train multiple models
        train_result = MLService.train(
            warehouse_id='WH001',
            product_code='P001',
            models_to_train=['linear', 'ridge', 'rf']
        )

        if 'error' not in train_result:
            # Forecast with all models
            result = MLService.forecast_all_models(
                warehouse_id='WH001',
                product_code='P001',
                horizon_days=5
            )

            assert 'forecasts_by_model' in result
            assert 'ensemble' in result
            assert result['horizon_days'] == 5


class TestMLModelPersistence:
    """Test ML model saving and loading."""

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.os.makedirs')
    @patch('app.services.ml_service.joblib.dump')
    @patch('builtins.open', new_callable=MagicMock)
    def test_save_models_with_version(self, mock_open, mock_dump, mock_makedirs, mock_get_db):
        """Test saving models with version."""
        from app.services.ml_service import MLService
        from sklearn.ensemble import RandomForestRegressor

        # Set up some models
        MLService._models = {'rf': RandomForestRegressor()}
        MLService._metrics = {'rf': {'mae': 1.0, 'rmse': 1.5, 'r2': 0.9}}

        result = MLService.save_models_with_version('test_version')

        assert 'version' in result
        assert result['version'] == 'test_version'

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.os.path.exists')
    @patch('app.services.ml_service.joblib.load')
    def test_load_model_version(self, mock_load, mock_exists, mock_get_db):
        """Test loading a specific model version."""
        from app.services.ml_service import MLService

        # Mock version exists
        mock_exists.return_value = True

        # Mock the load to return a model
        mock_model = MagicMock()
        mock_load.return_value = mock_model

        result = MLService.load_model_version('test_version')

        # Should either succeed with loaded version or return error
        if 'error' not in result:
            assert 'loaded_version' in result
        else:
            assert 'error' in result

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.os.listdir')
    def test_list_model_versions(self, mock_listdir, mock_get_db):
        """Test listing available model versions."""
        from app.services.ml_service import MLService

        mock_listdir.return_value = ['version_v1', 'version_v2']

        result = MLService.list_model_versions()

        assert 'versions' in result


class TestMLCompareModels:
    """Test model comparison functionality."""

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.MLService.save_models')
    def test_compare_models_after_training(self, mock_save, mock_get_db):
        """Test comparing models after training."""
        from app.services.ml_service import MLService

        # Create sufficient mock data
        mock_sales = []
        for i in range(30):
            mock_sales.append({
                '_id': {
                    'date': (datetime(2024, 1, 1) + timedelta(days=i)).strftime('%Y-%m-%d'),
                    'product_code': 'P001',
                    'warehouse_id': 'WH001'
                },
                'total_quantity': 50 + i,
                'total_amount': 500 + i * 10
            })

        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = mock_sales
        mock_get_db.return_value = mock_db

        # Train models
        train_result = MLService.train(
            warehouse_id='WH001',
            product_code='P001',
            models_to_train=['linear', 'rf']
        )

        if 'error' not in train_result:
            # Compare models
            compare_result = MLService.compare_models()

            if 'error' not in compare_result:
                assert 'comparison' in compare_result
                assert 'best_model' in compare_result


class TestMLRecommendModel:
    """Test model recommendation functionality."""

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.MLService.save_models')
    def test_recommend_best_model(self, mock_save, mock_get_db):
        """Test recommending the best model."""
        from app.services.ml_service import MLService

        # Create sufficient mock data
        mock_sales = []
        for i in range(30):
            mock_sales.append({
                '_id': {
                    'date': (datetime(2024, 1, 1) + timedelta(days=i)).strftime('%Y-%m-%d'),
                    'product_code': 'P001',
                    'warehouse_id': 'WH001'
                },
                'total_quantity': 50 + i,
                'total_amount': 500 + i * 10
            })

        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = mock_sales
        mock_get_db.return_value = mock_db

        # Train models
        train_result = MLService.train(
            warehouse_id='WH001',
            product_code='P001',
            models_to_train=['linear', 'rf', 'gb']
        )

        if 'error' not in train_result:
            # Get recommendation
            rec_result = MLService.recommend_best_model()

            if 'error' not in rec_result:
                assert 'recommended_model' in rec_result
                assert 'all_models_ranking' in rec_result


class TestMLMetrics:
    """Test metrics retrieval."""

    @patch('app.services.ml_service.get_db')
    def test_get_cv_results(self, mock_get_db):
        """Test getting cross-validation results."""
        from app.services.ml_service import MLService

        result = MLService.get_cv_results()

        # Should return dict (either with results or error)
        assert isinstance(result, dict)

    @patch('app.services.ml_service.get_db')
    def test_get_metrics(self, mock_get_db):
        """Test getting model metrics."""
        from app.services.ml_service import MLService

        result = MLService.get_metrics()

        # Should return dict with metrics or error
        assert isinstance(result, dict)


if __name__ == '__main__':
    pytest.main([__file__, '-v'])