from flask import Blueprint, request
from app.models.product import Product
from app.utils.validators import token_required, validate_object_id, validate_required, serialize_doc
from app.utils.api_response import APIResponse

products_bp = Blueprint('products', __name__)

@products_bp.route('/', methods=['GET'])
@token_required
def get_products():
    skip = int(request.args.get('skip', 0))
    limit = min(int(request.args.get('limit', 50)), 100)  # 最大100条
    category = request.args.get('category')

    products = Product.find_all(skip=skip, limit=limit, category=category)
    total = Product.count(category=category)

    return APIResponse.paginated(
        items=products,
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        message='查询成功'
    )

@products_bp.route('/<product_id>', methods=['GET'])
@token_required
def get_product(product_id):
    object_id = validate_object_id(product_id)
    if not object_id:
        return APIResponse.error('无效的产品ID', 400)

    product = Product.find_by_id(object_id)
    if not product:
        return APIResponse.error('产品不存在', 404)

    return APIResponse.success(serialize_doc(product), message='查询成功')

@products_bp.route('/', methods=['POST'])
@token_required
def create_product():
    data = request.get_json()

    valid, error = validate_required(data, ['product_code', 'name', 'category', 'brand', 'unit_price'])
    if not valid:
        return APIResponse.error(error, 400)

    existing = Product.find_by_code(data['product_code'])
    if existing:
        return APIResponse.error('产品编码已存在', 409)

    product = Product.create(
        product_code=data['product_code'],
        name=data['name'],
        name_en=data.get('name_en', ''),
        category=data['category'],
        brand=data['brand'],
        origin=data.get('origin', ''),
        alcohol_content=data.get('alcohol_content', 0),
        specification=data.get('specification', ''),
        unit_price=data['unit_price'],
        cost_price=data.get('cost_price', 0),
        supplier=data.get('supplier', ''),
        description=data.get('description', ''),
        image_url=data.get('image_url', '')
    )

    return APIResponse.created(serialize_doc(product), message='产品创建成功')

@products_bp.route('/<product_id>', methods=['PUT'])
@token_required
def update_product(product_id):
    object_id = validate_object_id(product_id)
    if not object_id:
        return APIResponse.error('无效的产品ID', 400)

    data = request.get_json()
    if not data:
        return APIResponse.error('未提供更新数据', 400)

    product = Product.update(object_id, data)
    return APIResponse.success(serialize_doc(product), message='产品更新成功')

@products_bp.route('/<product_id>', methods=['DELETE'])
@token_required
def delete_product(product_id):
    object_id = validate_object_id(product_id)
    if not object_id:
        return APIResponse.error('无效的产品ID', 400)

    success = Product.delete(object_id)
    if not success:
        return APIResponse.error('产品不存在或删除失败', 404)

    return APIResponse.success(message='产品删除成功')

@products_bp.route('/search', methods=['GET'])
@token_required
def search_products():
    """产品搜索"""
    keyword = request.args.get('keyword', '')
    category = request.args.get('category')
    skip = int(request.args.get('skip', 0))
    limit = min(int(request.args.get('limit', 20)), 100)

    products = Product.find_all(
        skip=skip,
        limit=limit,
        category=category,
        search=keyword if keyword else None
    )
    total = Product.count(category=category)

    return APIResponse.paginated(
        items=products,
        total=total,
        page=skip // limit + 1,
        page_size=limit,
        message='搜索成功'
    )
