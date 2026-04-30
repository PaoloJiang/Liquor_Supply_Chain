from flask import Blueprint, request
from app.models.customer import Customer
from app.utils.decorators import token_required
from app.utils.validators import serialize_doc, validate_object_id
from app.utils.api_response import APIResponse

customers_bp = Blueprint('customers', __name__)

@customers_bp.route('/', methods=['GET'])
@token_required
def get_customers():
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 50))
    member_level = request.args.get('member_level')

    try:
        customers = Customer.find_all(skip=skip, limit=limit, member_level=member_level)
        total = Customer.count(member_level=member_level)

        return APIResponse.paginated_v2(
            items=customers,
            total=total,
            skip=skip,
            limit=limit,
            message='查询成功'
        )
    except Exception as e:
        return APIResponse.error(str(e), 500)

@customers_bp.route('/<customer_id>', methods=['GET'])
@token_required
def get_customer(customer_id):
    object_id = validate_object_id(customer_id)
    if not object_id:
        return APIResponse.error('无效的客户ID', 400)

    try:
        customer = Customer.find_by_id(object_id)
        if not customer:
            return APIResponse.error('客户不存在', 404)

        return APIResponse.success(serialize_doc(customer), message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@customers_bp.route('/phone/<phone>', methods=['GET'])
@token_required
def get_customer_by_phone(phone):
    try:
        customer = Customer.find_by_phone(phone)
        if not customer:
            return APIResponse.error('客户不存在', 404)

        return APIResponse.success(serialize_doc(customer), message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@customers_bp.route('/', methods=['POST'])
@token_required
def create_customer():
    data = request.get_json()

    required_fields = ['name', 'phone', 'customer_type']
    for field in required_fields:
        if not data.get(field):
            return APIResponse.error(f'{field} 不能为空', 400)

    try:
        customer = Customer.create(
            customer_type=data['customer_type'],
            name=data['name'],
            phone=data['phone'],
            email=data.get('email', ''),
            address=data.get('address', ''),
            member_level=data.get('member_level', 'regular'),
            birthday=data.get('birthday'),
            points=data.get('points', 0)
        )

        return APIResponse.created(customer, message='客户创建成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@customers_bp.route('/<customer_id>', methods=['PUT'])
@token_required
def update_customer(customer_id):
    object_id = validate_object_id(customer_id)
    if not object_id:
        return APIResponse.error('无效的客户ID', 400)

    data = request.get_json()
    if not data:
        return APIResponse.error('未提供更新数据', 400)

    try:
        customer = Customer.update(object_id, data)
        return APIResponse.success(serialize_doc(customer), message='客户更新成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@customers_bp.route('/<customer_id>/points', methods=['POST'])
@token_required
def add_points(customer_id):
    object_id = validate_object_id(customer_id)
    if not object_id:
        return APIResponse.error('无效的客户ID', 400)

    data = request.get_json()
    points = data.get('points', 0)

    try:
        Customer.add_points(object_id, points)
        customer = Customer.find_by_id(object_id)

        return APIResponse.success(serialize_doc(customer), message='积分添加成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)
