from flask import Blueprint, request
from app.models.supplier import Supplier
from app.utils.decorators import token_required, admin_required
from app.utils.validators import serialize_doc, validate_object_id
from app.utils.api_response import APIResponse

suppliers_bp = Blueprint('suppliers', __name__)

@suppliers_bp.route('/', methods=['GET'])
@token_required
def get_suppliers():
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 50))

    try:
        suppliers = Supplier.find_all(skip=skip, limit=limit)
        total = Supplier.count()

        return APIResponse.paginated_v2(
            items=suppliers,
            total=total,
            skip=skip,
            limit=limit,
            message='查询成功'
        )
    except Exception as e:
        return APIResponse.error(str(e), 500)

@suppliers_bp.route('/<supplier_id>', methods=['GET'])
@token_required
def get_supplier(supplier_id):
    object_id = validate_object_id(supplier_id)
    if not object_id:
        return APIResponse.error('无效的供应商ID', 400)

    try:
        supplier = Supplier.find_by_id(object_id)
        if not supplier:
            return APIResponse.error('供应商不存在', 404)

        return APIResponse.success(serialize_doc(supplier), message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@suppliers_bp.route('/', methods=['POST'])
@token_required
def create_supplier():
    data = request.get_json()

    required_fields = ['name', 'contact_person', 'phone']
    for field in required_fields:
        if not data.get(field):
            return APIResponse.error(f'{field} 不能为空', 400)

    try:
        supplier = Supplier.create(
            name=data['name'],
            contact_person=data['contact_person'],
            phone=data['phone'],
            email=data.get('email', ''),
            address=data.get('address', ''),
            categories=data.get('categories', []),
            bank_account=data.get('bank_account', ''),
            tax_id=data.get('tax_id', '')
        )

        return APIResponse.created(supplier, message='供应商创建成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@suppliers_bp.route('/<supplier_id>', methods=['PUT'])
@token_required
def update_supplier(supplier_id):
    object_id = validate_object_id(supplier_id)
    if not object_id:
        return APIResponse.error('无效的供应商ID', 400)

    data = request.get_json()
    if not data:
        return APIResponse.error('未提供更新数据', 400)

    try:
        supplier = Supplier.update(object_id, data)
        return APIResponse.success(serialize_doc(supplier), message='供应商更新成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@suppliers_bp.route('/<supplier_id>', methods=['DELETE'])
@token_required
def delete_supplier(supplier_id):
    object_id = validate_object_id(supplier_id)
    if not object_id:
        return APIResponse.error('无效的供应商ID', 400)

    try:
        Supplier.delete(object_id)
        return APIResponse.success(message='供应商删除成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)
