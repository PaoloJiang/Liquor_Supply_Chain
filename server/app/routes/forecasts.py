from flask import Blueprint, request, jsonify
from datetime import datetime
from app.models.forecast import Forecast
from app.models.product import Product
from app.services.ml_service import MLService
from app.utils.decorators import token_required
from app.utils.validators import serialize_doc, validate_object_id

forecasts_bp = Blueprint('forecasts', __name__)

@forecasts_bp.route('/', methods=['GET'])
@token_required
def get_forecasts():
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 50))
    status = request.args.get('status')
    product_code = request.args.get('product_code')

    forecasts = Forecast.find_all(
        skip=skip, limit=limit, status=status, product_code=product_code
    )
    total = Forecast.count(status=status, product_code=product_code)

    return jsonify({'forecasts': forecasts, 'total': total}), 200

@forecasts_bp.route('/<forecast_id>', methods=['GET'])
@token_required
def get_forecast(forecast_id):
    object_id = validate_object_id(forecast_id)
    if not object_id:
        return jsonify({'error': 'Invalid forecast ID'}), 400

    forecast = Forecast.find_by_id(object_id)
    if not forecast:
        return jsonify({'error': 'Forecast not found'}), 404

    return jsonify(serialize_doc(forecast)), 200

@forecasts_bp.route('/generate', methods=['POST'])
@token_required
def generate_forecast():
    data = request.get_json()

    product_id = data.get('product_id')
    product_code = data.get('product_code')
    forecast_period = data.get('forecast_period', datetime.now().strftime('%Y-%m'))
    model_type = data.get('model_type', 'random_forest')

    if not product_code:
        return jsonify({'error': 'product_code is required'}), 400

    product = None
    if product_id:
        product = Product.find_by_id(product_id)
    else:
        product = Product.find_by_code(product_code)

    if not product:
        return jsonify({'error': 'Product not found'}), 404

    try:
        # 使用 forecast 方法进行单个预测
        forecast = MLService.forecast(
            warehouse_id='WH-001',  # 默认仓库
            product_code=product['product_code'],
            horizon_days=30,
            model_type=model_type
        )
        if 'error' in forecast:
            return jsonify({'error': forecast['error']}), 400
        return jsonify({'message': 'Forecast generated successfully', 'forecast': forecast}), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400

@forecasts_bp.route('/batch-generate', methods=['POST'])
@token_required
def batch_generate_forecast():
    data = request.get_json()

    product_codes = data.get('product_codes', [])
    forecast_period = data.get('forecast_period', datetime.now().strftime('%Y-%m'))
    model_type = data.get('model_type', 'random_forest')

    if not product_codes:
        products = Product.find_all(skip=0, limit=100)
        product_codes = [p['product_code'] for p in products]

    # 对每个产品使用 forecast_all_models 进行预测
    results = []
    for code in product_codes:
        forecast_result = MLService.forecast_all_models(
            warehouse_id='WH-001',  # 默认仓库
            product_code=code,
            horizon_days=30,
            model_type=model_type
        )
        if 'error' not in forecast_result:
            results.append({
                'product_code': code,
                'forecast': forecast_result
            })

    return jsonify({
        'message': f'Batch forecast completed for {len(product_codes)} products',
        'results': results
    }), 201

@forecasts_bp.route('/<forecast_id>/status', methods=['PUT'])
@token_required
def update_forecast_status(forecast_id):
    object_id = validate_object_id(forecast_id)
    if not object_id:
        return jsonify({'error': 'Invalid forecast ID'}), 400

    data = request.get_json()
    new_status = data.get('status')

    if new_status not in Forecast.STATUSES:
        return jsonify({'error': f'Invalid status. Must be one of: {Forecast.STATUSES}'}), 400

    Forecast.update_status(object_id, new_status)

    return jsonify({'message': 'Forecast status updated successfully'}), 200

@forecasts_bp.route('/latest/<product_code>', methods=['GET'])
@token_required
def get_latest_forecast(product_code):
    forecast = Forecast.get_latest_by_product(product_code)

    if not forecast:
        return jsonify({'error': 'No forecast found for this product'}), 404

    return jsonify(serialize_doc(forecast)), 200

@forecasts_bp.route('/predict/<product_code>', methods=['GET'])
@token_required
def predict_sales(product_code):
    model_type = request.args.get('model_type', 'random_forest')

    result = MLService.predict_sales(product_code, model_type)

    if not result:
        return jsonify({'error': 'Insufficient data for prediction'}), 400

    return jsonify({
        'product_code': product_code,
        'model_type': model_type,
        'prediction': result
    }), 200

@forecasts_bp.route('/safety-stock/<product_code>', methods=['GET'])
@token_required
def get_safety_stock(product_code):
    safety_stock = MLService.calculate_safety_stock(product_code)
    reorder_point = MLService.calculate_reorder_point(product_code)

    return jsonify({
        'product_code': product_code,
        'safety_stock': safety_stock,
        'reorder_point': reorder_point
    }), 200
