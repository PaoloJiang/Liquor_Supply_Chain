from flask import Blueprint, request, jsonify
from app.services.ml_service import MLService
from app.services.replenishment_service import ReplenishmentService
from app.services.baseline_service import BaselineService
from app.services.model_evaluation_service import ModelEvaluationService
from app.utils.decorators import token_required
from app.utils.db import get_db

ml_bp = Blueprint('ml', __name__)

@ml_bp.route('/train', methods=['POST'])
@token_required
def train_model():
    try:
        data = request.get_json() or {}
        warehouse_id = data.get('warehouse_id')
        product_code = data.get('product_code')
        models_to_train = data.get('models', ['linear', 'ridge', 'rf', 'gb', 'svr', 'knn'])
        auto_tune = data.get('auto_tune', False)
        tune_iter = int(data.get('tune_iter', 20))

        result = MLService.train(
            warehouse_id=warehouse_id,
            product_code=product_code,
            models_to_train=models_to_train,
            auto_tune=auto_tune,
            tune_iter=tune_iter
        )

        if 'error' in result:
            return jsonify(result), 400

        return jsonify({
            'message': 'Models trained successfully',
            'metrics': result,
            'trained_models': models_to_train,
            'feature_count': result.get('feature_count', 0)
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/models/available', methods=['GET'])
@token_required
def get_available_models():
    try:
        models = MLService.get_available_models()
        return jsonify(models)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/models/compare', methods=['GET'])
@token_required
def compare_models():
    try:
        result = MLService.compare_models()
        if 'error' in result:
            return jsonify(result), 400
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/models/recommend', methods=['GET'])
@token_required
def recommend_model():
    try:
        warehouse_id = request.args.get('warehouse_id')
        product_code = request.args.get('product_code')

        result = MLService.recommend_best_model(warehouse_id, product_code)

        if 'error' in result:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/models/cv-results', methods=['GET'])
@token_required
def get_cv_results():
    try:
        results = MLService.get_cv_results()
        if 'error' in results:
            return jsonify(results), 400
        return jsonify(results)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/models/versions', methods=['GET'])
@token_required
def list_model_versions():
    try:
        result = MLService.list_model_versions()
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/models/load-version', methods=['POST'])
@token_required
def load_model_version():
    try:
        data = request.get_json() or {}
        version_name = data.get('version_name')

        if not version_name:
            return jsonify({'error': 'version_name is required'}), 400

        result = MLService.load_model_version(version_name)
        if 'error' in result:
            return jsonify(result), 404

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/models/save-version', methods=['POST'])
@token_required
def save_model_version():
    try:
        data = request.get_json() or {}
        version_name = data.get('version_name')

        result = MLService.save_models_with_version(version_name)
        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/tune', methods=['POST'])
@token_required
def tune_model():
    try:
        data = request.get_json() or {}
        warehouse_id = data.get('warehouse_id')
        product_code = data.get('product_code')
        model_type = data.get('model_type', 'rf')
        cv_folds = int(data.get('cv_folds', 5))

        result = MLService.tune_hyperparameters(
            warehouse_id=warehouse_id,
            product_code=product_code,
            model_type=model_type,
            cv_folds=cv_folds
        )

        if 'error' in result:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/forecast/ensemble', methods=['GET'])
@token_required
def get_ensemble_forecast():
    try:
        warehouse_id = request.args.get('warehouse_id')
        product_code = request.args.get('product_code')
        horizon_days = int(request.args.get('horizon_days', 7))
        ensemble_method = request.args.get('ensemble_method', 'weighted')

        if not warehouse_id:
            return jsonify({'error': 'warehouse_id is required'}), 400
        if not product_code:
            return jsonify({'error': 'product_code is required'}), 400

        result = MLService.forecast_all_models(
            warehouse_id=warehouse_id,
            product_code=product_code,
            horizon_days=horizon_days,
            ensemble_method=ensemble_method
        )

        if 'error' in result:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/forecast', methods=['GET'])
@token_required
def get_forecast():
    try:
        warehouse_id = request.args.get('warehouse_id')
        product_code = request.args.get('product_code')
        horizon_days = int(request.args.get('horizon_days', 7))
        model_type = request.args.get('model_type')  # None means auto-select best

        if not warehouse_id:
            return jsonify({'error': 'warehouse_id is required'}), 400
        if not product_code:
            return jsonify({'error': 'product_code is required'}), 400

        result = MLService.forecast(
            warehouse_id=warehouse_id,
            product_code=product_code,
            horizon_days=horizon_days,
            model_type=model_type
        )

        if 'error' in result:
            return jsonify(result), 400

        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/baseline', methods=['GET'])
@token_required
def get_baseline_forecast():
    try:
        warehouse_id = request.args.get('warehouse_id')
        product_code = request.args.get('product_code')
        horizon_days = int(request.args.get('horizon_days', 7))
        window = int(request.args.get('window', 7))
        method = request.args.get('method', 'ma')

        if not warehouse_id:
            return jsonify({'error': 'warehouse_id is required'}), 400
        if not product_code:
            return jsonify({'error': 'product_code is required'}), 400

        result = BaselineService.forecast(
            warehouse_id=warehouse_id,
            product_code=product_code,
            horizon_days=horizon_days,
            window=window,
            method=method
        )

        if 'error' in result:
            return jsonify(result), 400

        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/compare', methods=['GET'])
@token_required
def compare_models_evaluation():
    try:
        warehouse_id = request.args.get('warehouse_id')
        product_code = request.args.get('product_code')
        horizon_days = int(request.args.get('horizon_days', 7))
        window = int(request.args.get('window', 7))

        if not warehouse_id:
            return jsonify({'error': 'warehouse_id is required'}), 400
        if not product_code:
            return jsonify({'error': 'product_code is required'}), 400

        result = ModelEvaluationService.evaluate_models(
            warehouse_id=warehouse_id,
            product_code=product_code,
            horizon_days=horizon_days,
            window=window
        )

        if 'error' in result:
            return jsonify(result), 400

        return jsonify(result)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/evaluation/history', methods=['GET'])
@token_required
def get_evaluation_history():
    try:
        warehouse_id = request.args.get('warehouse_id')
        product_code = request.args.get('product_code')
        limit = int(request.args.get('limit', 50))

        history = ModelEvaluationService.get_evaluation_history(
            warehouse_id=warehouse_id,
            product_code=product_code,
            limit=limit
        )

        return jsonify({'evaluations': history})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/evaluation/summary', methods=['GET'])
@token_required
def get_evaluation_summary():
    try:
        warehouse_id = request.args.get('warehouse_id')

        summary = ModelEvaluationService.get_evaluation_summary(
            warehouse_id=warehouse_id
        )

        return jsonify(summary)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/metrics', methods=['GET'])
@token_required
def get_metrics():
    try:
        metrics = MLService.get_metrics()
        if 'error' in metrics:
            return jsonify(metrics), 400
        return jsonify(metrics)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@ml_bp.route('/replenishment', methods=['GET'])
@token_required
def get_replenishment():
    try:
        db = get_db()
        warehouse_id = request.args.get('warehouse_id')
        lead_time_days = int(request.args.get('lead_time_days', 7))
        safety_stock_days = int(request.args.get('safety_stock_days', 3))
        order_cycle_days = int(request.args.get('order_cycle_days', 7))
        horizon_days = int(request.args.get('horizon_days', 7))

        query = {}
        if warehouse_id:
            query['warehouse_id'] = warehouse_id

        inventory_items = list(db.inventory.find(query).limit(100))

        products = list(db.products.find({'is_active': True}))
        products_map = {p['product_code']: p for p in products}

        result = ReplenishmentService.generate_suggestions_batch(
            ml_forecast_func=MLService.forecast,
            inventory_items=inventory_items,
            products_map=products_map,
            warehouse_id=warehouse_id,
            lead_time_days=lead_time_days,
            safety_stock_days=safety_stock_days,
            order_cycle_days=order_cycle_days,
            horizon_days=horizon_days
        )

        if 'error' in result:
            return jsonify(result), 400

        return jsonify(result)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
