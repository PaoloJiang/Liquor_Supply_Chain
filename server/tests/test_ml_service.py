"""
ML Service unit tests
"""
import pytest
import numpy as np
import pandas as pd
from datetime import datetime, timedelta
from unittest.mock import MagicMock, patch


class TestChineseHolidays:
    """Test Chinese holiday detection."""

    @patch('app.services.ml_service.get_db')
    def test_is_chinese_holiday_spring_festival(self, mock_get_db):
        """Test Spring Festival holiday detection (January 21 - February 20)."""
        from app.services.ml_service import MLService

        # January dates (should be holiday)
        assert MLService._is_chinese_holiday(datetime(2024, 1, 25)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 1, 21)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 2, 15)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 2, 20)) == True

        # Outside range (should not be holiday)
        assert MLService._is_chinese_holiday(datetime(2024, 1, 20)) == False
        assert MLService._is_chinese_holiday(datetime(2024, 2, 21)) == False
        assert MLService._is_chinese_holiday(datetime(2024, 3, 1)) == False

    @patch('app.services.ml_service.get_db')
    def test_is_chinese_holiday_qingming(self, mock_get_db):
        """Test Qingming Festival detection (April 4-6)."""
        from app.services.ml_service import MLService

        assert MLService._is_chinese_holiday(datetime(2024, 4, 4)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 4, 5)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 4, 6)) == True

        assert MLService._is_chinese_holiday(datetime(2024, 4, 3)) == False
        assert MLService._is_chinese_holiday(datetime(2024, 4, 7)) == False

    @patch('app.services.ml_service.get_db')
    def test_is_chinese_holiday_labor_day(self, mock_get_db):
        """Test Labor Day detection (May 1)."""
        from app.services.ml_service import MLService

        assert MLService._is_chinese_holiday(datetime(2024, 5, 1)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 5, 2)) == False

    @patch('app.services.ml_service.get_db')
    def test_is_chinese_holiday_national_day(self, mock_get_db):
        """Test National Day holiday detection (October 1-7)."""
        from app.services.ml_service import MLService

        assert MLService._is_chinese_holiday(datetime(2024, 10, 1)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 10, 7)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 10, 8)) == False
        # Note: 9/30 may be True due to Mid-Autumn Festival overlap (Sep 7 - Oct 6)
        assert MLService._is_chinese_holiday(datetime(2024, 9, 28)) == True  # Mid-Autumn

    @patch('app.services.ml_service.get_db')
    def test_is_near_holiday(self, mock_get_db):
        """Test near-holiday detection."""
        from app.services.ml_service import MLService

        # National Day is October 1-7, so days around should be "near"
        assert MLService._is_near_holiday(datetime(2024, 9, 28)) == True
        assert MLService._is_near_holiday(datetime(2024, 10, 8)) == True
        # 10/10 is near Mid-Autumn (Oct 6 is the boundary, so Oct 10 is 4 days after)
        assert MLService._is_near_holiday(datetime(2024, 10, 10)) == True

    @patch('app.services.ml_service.get_db')
    def test_is_chinese_holiday_new_year(self, mock_get_db):
        """Test New Year detection (January 1)."""
        from app.services.ml_service import MLService

        assert MLService._is_chinese_holiday(datetime(2024, 1, 1)) == True
        assert MLService._is_chinese_holiday(datetime(2024, 1, 2)) == False


class TestPrepareFeatures:
    """Test feature preparation."""

    @patch('app.services.ml_service.get_db')
    def test_prepare_features_basic(self, mock_get_db):
        """Test basic feature preparation."""
        from app.services.ml_service import MLService

        # Create sample data
        df = pd.DataFrame([
            {'date': '2024-01-01', 'product_code': 'P001', 'warehouse_id': 'WH001', 'quantity': 100, 'amount': 1000},
            {'date': '2024-01-02', 'product_code': 'P001', 'warehouse_id': 'WH001', 'quantity': 120, 'amount': 1200},
            {'date': '2024-01-03', 'product_code': 'P001', 'warehouse_id': 'WH001', 'quantity': 80, 'amount': 800},
        ])

        result = MLService.prepare_features(df)

        # Check time features exist
        assert 'weekday' in result.columns
        assert 'month' in result.columns
        assert 'day' in result.columns
        assert 'is_weekend' in result.columns

        # Check holiday features exist
        assert 'is_holiday' in result.columns
        assert 'is_holiday_near' in result.columns

        # Check lag features exist
        assert 'lag_1' in result.columns
        assert 'lag_7' in result.columns

        # Check rolling features exist
        assert 'rolling_mean_7' in result.columns
        assert 'rolling_std_7' in result.columns

    @patch('app.services.ml_service.get_db')
    def test_prepare_features_handles_nan(self, mock_get_db):
        """Test that NaN values are handled properly."""
        from app.services.ml_service import MLService

        df = pd.DataFrame([
            {'date': '2024-01-01', 'product_code': 'P001', 'warehouse_id': 'WH001', 'quantity': 100, 'amount': 1000},
            {'date': '2024-01-02', 'product_code': 'P001', 'warehouse_id': 'WH001', 'quantity': 120, 'amount': 1200},
        ])

        result = MLService.prepare_features(df)

        # Should not contain NaN or inf values
        assert not result.isnull().any().any()
        assert not np.isinf(result.select_dtypes(include=[np.number])).any().any()

    @patch('app.services.ml_service.get_db')
    def test_prepare_features_weekend_detection(self, mock_get_db):
        """Test weekend detection in features."""
        from app.services.ml_service import MLService

        # Monday = 0, Sunday = 6
        df = pd.DataFrame([
            {'date': '2024-01-01', 'product_code': 'P001', 'warehouse_id': 'WH001', 'quantity': 100, 'amount': 1000},  # Monday
            {'date': '2024-01-06', 'product_code': 'P001', 'warehouse_id': 'WH001', 'quantity': 120, 'amount': 1200},  # Saturday
            {'date': '2024-01-07', 'product_code': 'P001', 'warehouse_id': 'WH001', 'quantity': 80, 'amount': 800},    # Sunday
        ])

        result = MLService.prepare_features(df)

        # is_weekend should be 0 for Monday, 1 for Saturday and Sunday
        assert result.loc[result['date'] == '2024-01-01', 'is_weekend'].values[0] == 0
        assert result.loc[result['date'] == '2024-01-06', 'is_weekend'].values[0] == 1
        assert result.loc[result['date'] == '2024-01-07', 'is_weekend'].values[0] == 1


class TestModelInstances:
    """Test model instance creation."""

    @patch('app.services.ml_service.get_db')
    def test_get_model_instance_linear(self, mock_get_db):
        """Test Linear Regression model creation."""
        from app.services.ml_service import MLService
        from sklearn.linear_model import LinearRegression

        model = MLService._get_model_instance('linear')
        assert model is not None
        assert isinstance(model, LinearRegression)

    @patch('app.services.ml_service.get_db')
    def test_get_model_instance_ridge(self, mock_get_db):
        """Test Ridge model creation."""
        from app.services.ml_service import MLService
        from sklearn.linear_model import Ridge

        model = MLService._get_model_instance('ridge')
        assert model is not None
        assert isinstance(model, Ridge)

        # Test with custom alpha
        model_custom = MLService._get_model_instance('ridge', custom_params={'alpha': 10.0})
        assert model_custom.alpha == 10.0

    @patch('app.services.ml_service.get_db')
    def test_get_model_instance_rf(self, mock_get_db):
        """Test Random Forest model creation."""
        from app.services.ml_service import MLService
        from sklearn.ensemble import RandomForestRegressor

        model = MLService._get_model_instance('rf')
        assert model is not None
        assert isinstance(model, RandomForestRegressor)
        assert model.n_estimators == MLService.DEFAULT_N_ESTIMATORS

        # Test with custom params
        model_custom = MLService._get_model_instance('rf', custom_params={'n_estimators': 200, 'max_depth': 15})
        assert model_custom.n_estimators == 200
        assert model_custom.max_depth == 15

    @patch('app.services.ml_service.get_db')
    def test_get_model_instance_gb(self, mock_get_db):
        """Test Gradient Boosting model creation."""
        from app.services.ml_service import MLService
        from sklearn.ensemble import GradientBoostingRegressor

        model = MLService._get_model_instance('gb')
        assert model is not None
        assert isinstance(model, GradientBoostingRegressor)

    @patch('app.services.ml_service.get_db')
    def test_get_model_instance_svr(self, mock_get_db):
        """Test SVR model creation."""
        from app.services.ml_service import MLService
        from sklearn.svm import SVR

        model = MLService._get_model_instance('svr')
        assert model is not None
        assert isinstance(model, SVR)

    @patch('app.services.ml_service.get_db')
    def test_get_model_instance_knn(self, mock_get_db):
        """Test KNN model creation."""
        from app.services.ml_service import MLService
        from sklearn.neighbors import KNeighborsRegressor

        model = MLService._get_model_instance('knn')
        assert model is not None
        assert isinstance(model, KNeighborsRegressor)
        assert model.n_neighbors == MLService.DEFAULT_K_NEIGHBORS

    @patch('app.services.ml_service.get_db')
    def test_get_model_instance_unknown(self, mock_get_db):
        """Test unknown model type returns None."""
        from app.services.ml_service import MLService

        model = MLService._get_model_instance('unknown_model')
        assert model is None


class TestAvailableModels:
    """Test available models listing."""

    @patch('app.services.ml_service.get_db')
    def test_get_available_models(self, mock_get_db):
        """Test listing available models."""
        from app.services.ml_service import MLService

        models = MLService.get_available_models()

        assert 'linear' in models
        assert 'ridge' in models
        assert 'rf' in models
        assert 'gb' in models
        assert 'svr' in models
        assert 'knn' in models

        # Check structure
        assert models['linear']['name'] == 'linear'
        assert 'display_name' in models['linear']
        assert 'is_trained' in models['linear']


class TestPrepareDataframe:
    """Test DataFrame preparation from sales data."""

    @patch('app.services.ml_service.get_db')
    def test_prepare_dataframe_basic(self, mock_get_db):
        """Test basic DataFrame preparation."""
        from app.services.ml_service import MLService

        sales_data = [
            {'_id': {'date': '2024-01-01', 'product_code': 'P001', 'warehouse_id': 'WH001'}, 'total_quantity': 100, 'total_amount': 1000},
            {'_id': {'date': '2024-01-02', 'product_code': 'P001', 'warehouse_id': 'WH001'}, 'total_quantity': 120, 'total_amount': 1200},
        ]

        df = MLService._prepare_dataframe(sales_data)

        assert len(df) == 2
        assert 'date' in df.columns
        assert 'product_code' in df.columns
        assert 'warehouse_id' in df.columns
        assert 'quantity' in df.columns
        assert 'amount' in df.columns

    @patch('app.services.ml_service.get_db')
    def test_prepare_dataframe_negative_quantity(self, mock_get_db):
        """Test that negative quantities are converted to positive."""
        from app.services.ml_service import MLService

        sales_data = [
            {'_id': {'date': '2024-01-01', 'product_code': 'P001', 'warehouse_id': 'WH001'}, 'total_quantity': -100, 'total_amount': -1000},
        ]

        df = MLService._prepare_dataframe(sales_data)

        assert df['quantity'].values[0] == 100  # Quantity is converted to abs
        # Amount is NOT converted to abs in the actual code (preserves sign)


class TestMetrics:
    """Test metrics and comparison."""

    @patch('app.services.ml_service.get_db')
    def test_get_metrics_with_loaded_models(self, mock_get_db):
        """Test get_metrics when models are loaded from disk."""
        from app.services.ml_service import MLService

        # Metrics are loaded from disk if models were previously trained
        result = MLService.get_metrics()

        # If models were trained before, metrics will be available
        # Otherwise will return error
        if 'error' in result:
            assert result['error'] == 'No metrics available. Please train the model first.'
        else:
            # Should have metrics structure
            assert isinstance(result, dict)

    @patch('app.services.ml_service.get_db')
    def test_compare_models_no_metrics(self, mock_get_db):
        """Test compare_models when no metrics available."""
        from app.services.ml_service import MLService

        # Reset class state
        MLService._metrics = None

        result = MLService.compare_models()

        assert 'error' in result

    @patch('app.services.ml_service.get_db')
    def test_get_cv_results_no_metrics(self, mock_get_db):
        """Test get_cv_results when no metrics available."""
        from app.services.ml_service import MLService

        # Reset class state
        MLService._metrics = None

        result = MLService.get_cv_results()

        assert 'error' in result


class TestRecommendBestModel:
    """Test model recommendation."""

    @patch('app.services.ml_service.get_db')
    def test_recommend_best_model_no_models(self, mock_get_db):
        """Test recommend when no models trained."""
        from app.services.ml_service import MLService

        # Reset class state
        MLService._models = {}
        MLService._metrics = None

        result = MLService.recommend_best_model()

        assert 'error' in result

    @patch('app.services.ml_service.get_db')
    def test_recommend_best_model_with_data(self, mock_get_db):
        """Test recommendation with trained models."""
        from app.services.ml_service import MLService
        from sklearn.ensemble import RandomForestRegressor

        # Set up mock metrics AND models (both required for recommendation)
        MLService._metrics = {
            'trained_at': '2024-01-01',
            'samples': 100,
            'feature_count': 26,
            'linear': {'mae': 5.0, 'rmse': 6.0, 'r2': 0.8, 'cv_mae': 5.5},
            'rf': {'mae': 2.0, 'rmse': 3.0, 'r2': 0.9, 'cv_mae': 2.5},
            'gb': {'mae': 1.5, 'rmse': 2.0, 'r2': 0.95, 'cv_mae': 2.0}
        }
        # Must have models populated for recommend to work
        MLService._models = {
            'linear': RandomForestRegressor(),
            'rf': RandomForestRegressor(),
            'gb': RandomForestRegressor()
        }

        result = MLService.recommend_best_model()

        assert 'recommended_model' in result
        assert 'all_models_ranking' in result
        assert len(result['all_models_ranking']) == 3  # 3 models ranked

        # Best model should have lowest score (first in ranking)
        best = result['all_models_ranking'][0]
        assert best['rank'] == 1


class TestHyperparameterTuning:
    """Test hyperparameter tuning."""

    @patch('app.services.ml_service.get_db')
    def test_tune_hyperparameters_unknown_model(self, mock_get_db):
        """Test tuning with unknown model type."""
        from app.services.ml_service import MLService

        # Reset state
        MLService._models_loaded = True
        MLService._models = {}

        result = MLService.tune_hyperparameters(
            warehouse_id='WH001',
            product_code='P001',
            model_type='unknown_model'
        )

        assert 'error' in result

    @patch('app.services.ml_service.get_db')
    def test_tune_hyperparameters_insufficient_data(self, mock_get_db):
        """Test tuning with insufficient data."""
        from app.services.ml_service import MLService

        # Mock get_db to return empty sales data
        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = []
        mock_get_db.return_value = mock_db

        result = MLService.tune_hyperparameters(
            warehouse_id='WH001',
            product_code='P001',
            model_type='rf'
        )

        assert 'error' in result


class TestTraining:
    """Test model training."""

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.MLService.save_models')
    def test_train_insufficient_data(self, mock_save, mock_get_db):
        """Test training with insufficient data."""
        from app.services.ml_service import MLService

        # Mock get_db to return empty sales data
        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = []
        mock_get_db.return_value = mock_db

        result = MLService.train(
            warehouse_id='WH001',
            product_code='P001'
        )

        assert 'error' in result
        assert 'Insufficient' in result['error']

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.MLService.save_models')
    def test_train_with_models_list(self, mock_save, mock_get_db):
        """Test training with specific models list."""
        from app.services.ml_service import MLService

        # Create minimal sales data (10 records)
        mock_db = MagicMock()
        mock_db.sales_records.aggregate.return_value = [
            {'_id': {'date': f'2024-01-{i+1:02d}', 'product_code': 'P001', 'warehouse_id': 'WH001'},
             'total_quantity': 100 + i, 'total_amount': 1000 + i * 10}
            for i in range(10)
        ]
        mock_get_db.return_value = mock_db

        result = MLService.train(
            warehouse_id='WH001',
            product_code='P001',
            models_to_train=['linear', 'ridge']
        )

        # Should either succeed or return error about insufficient data
        if 'error' in result:
            assert 'Insufficient' in result['error'] or 'Need at least' in result['error']


class TestModelVersioning:
    """Test model versioning."""

    @patch('app.services.ml_service.get_db')
    @patch('app.services.ml_service.os.makedirs')
    @patch('app.services.ml_service.os.listdir')
    def test_list_model_versions(self, mock_listdir, mock_makedirs, mock_get_db):
        """Test listing model versions."""
        from app.services.ml_service import MLService

        # Mock os.listdir to return version directories
        mock_listdir.return_value = ['version_v1', 'version_v2', 'some_file.txt']

        result = MLService.list_model_versions()

        assert 'versions' in result


class TestGetBestModelForPrediction:
    """Test best model selection for prediction."""

    @patch('app.services.ml_service.get_db')
    def test_get_best_model_default(self, mock_get_db):
        """Test default model selection."""
        from app.services.ml_service import MLService

        # Reset state
        MLService._models = {}
        MLService._metrics = None

        # Should return 'rf' as default
        result = MLService.get_best_model_for_prediction()
        assert result == 'rf'


class TestEnhancedFeatureCols:
    """Test enhanced feature columns."""

    @patch('app.services.ml_service.get_db')
    def test_enhanced_feature_cols_count(self, mock_get_db):
        """Test that all expected features are defined."""
        from app.services.ml_service import MLService

        expected_features = [
            'weekday', 'month', 'day', 'day_of_year', 'week_of_year',
            'is_weekend', 'is_month_start', 'is_month_end',
            'is_holiday', 'is_holiday_near',
            'lag_1', 'lag_2', 'lag_3', 'lag_7', 'lag_14', 'lag_30',
            'rolling_mean_7', 'rolling_std_7', 'rolling_min_7', 'rolling_max_7',
            'rolling_mean_14', 'rolling_std_14',
            'rolling_mean_30', 'rolling_std_30',
            'trend_7', 'trend_30'
        ]

        assert MLService.ENHANCED_FEATURE_COLS == expected_features
        assert len(MLService.ENHANCED_FEATURE_COLS) == 26


class TestParamGrids:
    """Test hyperparameter grids."""

    @patch('app.services.ml_service.get_db')
    def test_param_grids_exist(self, mock_get_db):
        """Test that param grids are defined for all tunable models."""
        from app.services.ml_service import MLService

        assert 'rf' in MLService.PARAM_GRIDS
        assert 'gb' in MLService.PARAM_GRIDS
        assert 'ridge' in MLService.PARAM_GRIDS
        assert 'svr' in MLService.PARAM_GRIDS
        assert 'knn' in MLService.PARAM_GRIDS

        # Check RF has expected parameters
        assert 'n_estimators' in MLService.PARAM_GRIDS['rf']
        assert 'max_depth' in MLService.PARAM_GRIDS['rf']


class TestAvailableModelsDict:
    """Test AVAILABLE_MODELS dictionary."""

    @patch('app.services.ml_service.get_db')
    def test_available_models_chinese_names(self, mock_get_db):
        """Test that Chinese names are provided for all models."""
        from app.services.ml_service import MLService

        expected = {
            'linear': '线性回归',
            'ridge': '岭回归',
            'rf': '随机森林',
            'gb': '梯度提升',
            'svr': '支持向量回归',
            'knn': 'K近邻回归'
        }

        assert MLService.AVAILABLE_MODELS == expected


if __name__ == '__main__':
    pytest.main([__file__, '-v'])