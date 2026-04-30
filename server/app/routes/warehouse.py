from flask import Blueprint, request
from app.models.warehouse import Warehouse
from app.utils.decorators import token_required
from app.utils.validators import serialize_doc
from app.utils.api_response import APIResponse

warehouse_bp = Blueprint('warehouses', __name__)

@warehouse_bp.route('', methods=['GET'])
@token_required
def get_warehouses():
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 50))
        city = request.args.get('city')

        skip = (page - 1) * limit
        warehouses = Warehouse.find_all(skip=skip, limit=limit, city=city)
        total = Warehouse.count(city=city)

        return APIResponse.paginated_v2(
            items=warehouses,
            total=total,
            skip=skip,
            limit=limit,
            message='查询成功'
        )
    except Exception as e:
        return APIResponse.error(str(e), 500)

@warehouse_bp.route('/cities', methods=['GET'])
@token_required
def get_cities():
    try:
        cities = Warehouse.get_cities()
        return APIResponse.success({'cities': cities}, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@warehouse_bp.route('/<warehouse_id>', methods=['GET'])
@token_required
def get_warehouse(warehouse_id):
    try:
        warehouse = Warehouse.find_by_id(warehouse_id)
        if not warehouse:
            return APIResponse.error('仓库不存在', 404)
        return APIResponse.success(serialize_doc(warehouse), message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@warehouse_bp.route('', methods=['POST'])
@token_required
def create_warehouse():
    try:
        data = request.get_json()

        if not data.get('name'):
            return APIResponse.error('仓库名称不能为空', 400)
        if not data.get('city'):
            return APIResponse.error('城市不能为空', 400)
        if not data.get('address'):
            return APIResponse.error('地址不能为空', 400)

        warehouse = Warehouse.create(
            name=data['name'],
            city=data['city'],
            address=data['address'],
            manager_name=data.get('manager_name', ''),
            manager_phone=data.get('manager_phone', ''),
            description=data.get('description', ''),
            capacity=data.get('capacity')
        )

        return APIResponse.created(warehouse, message='仓库创建成功')
    except Exception as e:
        error_msg = str(e)
        if 'E11000 duplicate key' in error_msg or 'duplicate key' in error_msg.lower():
            return APIResponse.error('仓库编码已存在', 409)
        return APIResponse.error(error_msg, 500)

@warehouse_bp.route('/<warehouse_id>', methods=['PUT'])
@token_required
def update_warehouse(warehouse_id):
    try:
        data = request.get_json()
        warehouse = Warehouse.update(warehouse_id, data)
        if not warehouse:
            return APIResponse.error('仓库不存在', 404)
        return APIResponse.success(serialize_doc(warehouse), message='仓库更新成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@warehouse_bp.route('/<warehouse_id>', methods=['DELETE'])
@token_required
def delete_warehouse(warehouse_id):
    try:
        Warehouse.delete(warehouse_id)
        return APIResponse.success(message='仓库删除成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)
