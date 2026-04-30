from flask import Blueprint, request
from datetime import datetime
from app.utils.db import get_db
from app.models.inventory_log import InventoryLog
from app.models.product import Product
from app.utils.decorators import token_required
from app.utils.api_response import APIResponse

inventory_bp = Blueprint('inventory', __name__)

@inventory_bp.route('/logs', methods=['GET'])
@token_required
def get_logs():
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 50))
    log_type = request.args.get('log_type')
    product_code = request.args.get('product_code')

    try:
        logs = InventoryLog.find_all(
            skip=skip, limit=limit, log_type=log_type, product_code=product_code
        )
        total = InventoryLog.count(log_type=log_type, product_code=product_code)

        return APIResponse.paginated_v2(
            items=logs,
            total=total,
            skip=skip,
            limit=limit,
            message='查询成功'
        )
    except Exception as e:
        return APIResponse.error(str(e), 500)

@inventory_bp.route('/stock/<product_code>', methods=['GET'])
@token_required
def get_stock(product_code):
    try:
        warehouse_id = request.args.get('warehouse_id', 'WH-001')
        stock = InventoryLog.get_current_stock(product_code, warehouse_id)

        return APIResponse.success({
            'product_code': product_code,
            'warehouse_id': warehouse_id,
            'stock': stock
        }, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@inventory_bp.route('/stocks/batch', methods=['POST'])
@token_required
def get_stocks_batch():
    data = request.get_json()
    product_codes = data.get('product_codes', [])
    warehouse_id = data.get('warehouse_id', 'WH-001')

    if not product_codes:
        return APIResponse.error('product_codes 不能为空', 400)

    try:
        db = get_db()
        pipeline = [
            {'$match': {'product_code': {'$in': product_codes}, 'warehouse_id': warehouse_id}},
            {'$group': {
                '_id': '$product_code',
                'total_in': {'$sum': {'$cond': [{'$eq': ['$log_type', 'in']}, '$quantity', 0]}},
                'total_out': {'$sum': {'$cond': [{'$eq': ['$log_type', 'out']}, '$quantity', 0]}}
            }}
        ]
        results = list(db.inventory_logs.aggregate(pipeline))
        stock_map = {r['_id']: r['total_in'] - r['total_out'] for r in results}

        response = {}
        for code in product_codes:
            response[code] = stock_map.get(code, 0)

        return APIResponse.success({
            'stocks': response,
            'warehouse_id': warehouse_id
        }, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@inventory_bp.route('/in', methods=['POST'])
@token_required
def create_inventory_in():
    data = request.get_json()

    required_fields = ['product_id', 'product_code', 'warehouse_id', 'quantity', 'unit_cost', 'reference_no']
    for field in required_fields:
        if field not in data:
            return APIResponse.error(f'{field} 不能为空', 400)

    try:
        product = Product.find_by_id(data['product_id'])
        if not product:
            return APIResponse.error('产品不存在', 404)

        log = InventoryLog.create(
            log_type='in',
            product_id=data['product_id'],
            product_code=data['product_code'],
            warehouse_id=data['warehouse_id'],
            warehouse_name=data.get('warehouse_name', 'Main Warehouse'),
            quantity=data['quantity'],
            unit=data.get('unit', '瓶'),
            unit_cost=data['unit_cost'],
            total_amount=data['quantity'] * data['unit_cost'],
            reference_no=data['reference_no'],
            operator_id=data.get('operator_id', ''),
            operator_name=data.get('operator_name', ''),
            batch_no=data.get('batch_no'),
            expiry_date=data.get('expiry_date'),
            remarks=data.get('remarks', '')
        )

        return APIResponse.created(log, message='入库记录创建成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@inventory_bp.route('/out', methods=['POST'])
@token_required
def create_inventory_out():
    data = request.get_json()

    required_fields = ['product_id', 'product_code', 'warehouse_id', 'quantity', 'unit_cost', 'reference_no']
    for field in required_fields:
        if field not in data:
            return APIResponse.error(f'{field} 不能为空', 400)

    try:
        product = Product.find_by_id(data['product_id'])
        if not product:
            return APIResponse.error('产品不存在', 404)

        log = InventoryLog.create(
            log_type='out',
            product_id=data['product_id'],
            product_code=data['product_code'],
            warehouse_id=data['warehouse_id'],
            warehouse_name=data.get('warehouse_name', 'Main Warehouse'),
            quantity=data['quantity'],
            unit=data.get('unit', '瓶'),
            unit_cost=data['unit_cost'],
            total_amount=data['quantity'] * data['unit_cost'],
            reference_no=data['reference_no'],
            operator_id=data.get('operator_id', ''),
            operator_name=data.get('operator_name', ''),
            batch_no=data.get('batch_no'),
            expiry_date=data.get('expiry_date'),
            remarks=data.get('remarks', '')
        )

        return APIResponse.created(log, message='出库记录创建成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@inventory_bp.route('/transfer', methods=['POST'])
@token_required
def create_transfer():
    data = request.get_json()

    required_fields = ['product_id', 'product_code', 'from_warehouse', 'to_warehouse', 'quantity', 'reference_no']
    for field in required_fields:
        if field not in data:
            return APIResponse.error(f'{field} 不能为空', 400)

    try:
        out_log = InventoryLog.create(
            log_type='transfer',
            product_id=data['product_id'],
            product_code=data['product_code'],
            warehouse_id=data['from_warehouse'],
            warehouse_name=data.get('from_warehouse_name', 'From Warehouse'),
            quantity=data['quantity'],
            unit=data.get('unit', '瓶'),
            unit_cost=data.get('unit_cost', 0),
            total_amount=data['quantity'] * data.get('unit_cost', 0),
            reference_no=data['reference_no'],
            operator_id=data.get('operator_id', ''),
            operator_name=data.get('operator_name', ''),
            remarks=data.get('remarks', 'Transfer out')
        )

        in_log = InventoryLog.create(
            log_type='transfer',
            product_id=data['product_id'],
            product_code=data['product_code'],
            warehouse_id=data['to_warehouse'],
            warehouse_name=data.get('to_warehouse_name', 'To Warehouse'),
            quantity=data['quantity'],
            unit=data.get('unit', '瓶'),
            unit_cost=data.get('unit_cost', 0),
            total_amount=data['quantity'] * data.get('unit_cost', 0),
            reference_no=data['reference_no'],
            operator_id=data.get('operator_id', ''),
            operator_name=data.get('operator_name', ''),
            remarks=data.get('remarks', 'Transfer in')
        )

        return APIResponse.created({
            'out_log': out_log,
            'in_log': in_log
        }, message='调拨完成')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@inventory_bp.route('/low-stock', methods=['GET'])
@token_required
def get_low_stock():
    warehouse_id = request.args.get('warehouse_id')
    limit = int(request.args.get('limit', 50))
    threshold = int(request.args.get('threshold', 20))
    
    db = get_db()
    
    # Build match stage for filtering
    match_stage = {}
    if warehouse_id:
        match_stage['warehouse_id'] = warehouse_id
    
    # Build the pipeline with optional match stage
    if match_stage:
        pipeline = [
            {'$match': match_stage},
            {'$group': {
                '_id': {'product_code': '$product_code', 'warehouse_id': '$warehouse_id'},
                'product_name': {'$last': '$product_name'},
                'total_in': {'$sum': {'$cond': [{'$eq': ['$log_type', 'in']}, '$quantity', 0]}},
                'total_out': {'$sum': {'$cond': [{'$eq': ['$log_type', 'out']}, '$quantity', 0]}},
                'total_batch_out': {'$sum': {'$cond': [{'$eq': ['$log_type', 'batch']}, '$quantity', 0]}},
                'last_update': {'$max': '$created_at'}
            }},
            {'$project': {
                'product_code': '$_id.product_code',
                'warehouse_id': '$_id.warehouse_id',
                'product_name': 1,
                'current_stock': {'$subtract': ['$total_in', {'$add': ['$total_out', '$total_batch_out']}]},
                'last_update': 1
            }},
            {'$match': {'current_stock': {'$lte': threshold}}},
            {'$sort': {'current_stock': 1}},
            {'$limit': limit}
        ]
    else:
        pipeline = [
            {'$group': {
                '_id': {'product_code': '$product_code', 'warehouse_id': '$warehouse_id'},
                'product_name': {'$last': '$product_name'},
                'total_in': {'$sum': {'$cond': [{'$eq': ['$log_type', 'in']}, '$quantity', 0]}},
                'total_out': {'$sum': {'$cond': [{'$eq': ['$log_type', 'out']}, '$quantity', 0]}},
                'total_batch_out': {'$sum': {'$cond': [{'$eq': ['$log_type', 'batch']}, '$quantity', 0]}},
                'last_update': {'$max': '$created_at'}
            }},
            {'$project': {
                'product_code': '$_id.product_code',
                'warehouse_id': '$_id.warehouse_id',
                'product_name': 1,
                'current_stock': {'$subtract': ['$total_in', {'$add': ['$total_out', '$total_batch_out']}]},
                'last_update': 1
            }},
            {'$match': {'current_stock': {'$lte': threshold}}},
            {'$sort': {'current_stock': 1}},
            {'$limit': limit}
        ]
    
    try:
        results = list(db.inventory_logs.aggregate(pipeline))
        
        for item in results:
            item['product_id'] = str(item.get('_id', ''))
            if '_id' in item:
                del item['_id']
        
        return APIResponse.success({
            'items': results,
            'total': len(results)
        }, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@inventory_bp.route('/near-expiry', methods=['GET'])
@token_required
def get_near_expiry():
    warehouse_id = request.args.get('warehouse_id')
    limit = int(request.args.get('limit', 50))
    days = int(request.args.get('days', 30))
    
    from datetime import datetime, timedelta
    
    db = get_db()
    threshold_date = datetime.utcnow() + timedelta(days=days)
    
    match_stage = {'expiry_date': {'$ne': None, '$lte': threshold_date}}
    if warehouse_id:
        match_stage['warehouse_id'] = warehouse_id
    
    pipeline = [
        {'$match': match_stage},
        {'$group': {
            '_id': {'product_code': '$product_code', 'warehouse_id': '$warehouse_id'},
            'product_name': {'$last': '$product_name'},
            'quantity': {'$sum': '$quantity'},
            'expiry_date': {'$min': '$expiry_date'},
            'batch_no': {'$last': '$batch_no'}
        }},
        {'$project': {
            'product_code': '$_id.product_code',
            'warehouse_id': '$_id.warehouse_id',
            'product_name': 1,
            'quantity': 1,
            'expiry_date': 1,
            'batch_no': 1
        }},
        {'$sort': {'expiry_date': 1}},
        {'$limit': limit}
    ]
    
    try:
        results = list(db.inventory_logs.aggregate(pipeline))
        
        for item in results:
            if item.get('expiry_date'):
                item['days_until_expiry'] = (item['expiry_date'] - datetime.utcnow()).days
            del item['_id']
        
        return APIResponse.success({
            'items': results,
            'total': len(results)
        }, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@inventory_bp.route('/batch', methods=['POST'])
@token_required
def create_batch_sale():
    data = request.get_json()

    required_fields = ['product_id', 'product_code', 'warehouse_id', 'quantity', 'unit_cost', 'reference_no']
    for field in required_fields:
        if field not in data:
            return APIResponse.error(f'{field} 不能为空', 400)

    try:
        log = InventoryLog.create(
            log_type='batch',
            product_id=data['product_id'],
            product_code=data['product_code'],
            warehouse_id=data['warehouse_id'],
            warehouse_name=data.get('warehouse_name', 'Main Warehouse'),
            quantity=data['quantity'],
            unit=data.get('unit', '瓶'),
            unit_cost=data['unit_cost'],
            total_amount=data['quantity'] * data['unit_cost'],
            reference_no=data['reference_no'],
            operator_id=data.get('operator_id', ''),
            operator_name=data.get('operator_name', ''),
            batch_no=data.get('batch_no'),
            expiry_date=data.get('expiry_date'),
            remarks=data.get('remarks', '')
        )

        return APIResponse.created(log, message='批量销售记录创建成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)
