from flask import Blueprint, request
from datetime import datetime
from app.models.sales_record import SalesRecord
from app.models.product import Product
from app.utils.validators import token_required, validate_object_id, validate_required, serialize_doc
from app.utils.api_response import APIResponse

sales_bp = Blueprint('sales', __name__)

@sales_bp.route('/', methods=['GET'])
@token_required
def get_sales():
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 50))
    product_code = request.args.get('product_code')
    sale_type = request.args.get('sale_type')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if start_date:
        start_date = datetime.fromisoformat(start_date)
    if end_date:
        end_date = datetime.fromisoformat(end_date)

    try:
        sales = SalesRecord.find_all(
            skip=skip, limit=limit, product_code=product_code,
            sale_type=sale_type, start_date=start_date, end_date=end_date
        )
        total = SalesRecord.count(
            product_code=product_code, sale_type=sale_type,
            start_date=start_date, end_date=end_date
        )

        return APIResponse.paginated_v2(
            items=sales,
            total=total,
            skip=skip,
            limit=limit,
            message='查询成功'
        )
    except Exception as e:
        return APIResponse.error(str(e), 500)

@sales_bp.route('/<sale_id>', methods=['GET'])
@token_required
def get_sale(sale_id):
    object_id = validate_object_id(sale_id)
    if not object_id:
        return APIResponse.error('无效的销售记录ID', 400)

    try:
        sale = SalesRecord.find_by_id(object_id)
        if not sale:
            return APIResponse.error('销售记录不存在', 404)

        return APIResponse.success(serialize_doc(sale), message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@sales_bp.route('/', methods=['POST'])
@token_required
def create_sale():
    data = request.get_json()

    valid, error = validate_required(data, ['product_id', 'product_code', 'quantity', 'unit_price'])
    if not valid:
        return APIResponse.error(error, 400)

    try:
        product = Product.find_by_id(data['product_id'])
        if not product:
            return APIResponse.error('产品不存在', 404)

        total_amount = data['quantity'] * data['unit_price']
        discount = data.get('discount', 0)
        actual_amount = total_amount - discount

        sale = SalesRecord.create(
            sale_type=data.get('sale_type', 'retail'),
            product_id=data['product_id'],
            product_code=data['product_code'],
            product_name=product['name'],
            warehouse_id=data.get('warehouse_id', 'WH-001'),
            store_id=data.get('store_id', 'STORE-001'),
            store_name=data.get('store_name', 'Default Store'),
            quantity=data['quantity'],
            unit_price=data['unit_price'],
            total_amount=total_amount,
            discount=discount,
            actual_amount=actual_amount,
            payment_method=data.get('payment_method', 'cash'),
            customer_type=data.get('customer_type', 'regular'),
            salesperson_id=data.get('salesperson_id'),
            salesperson_name=data.get('salesperson_name', ''),
            sale_date=data.get('sale_date')
        )

        return APIResponse.created(serialize_doc(sale), message='销售记录创建成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@sales_bp.route('/summary', methods=['GET'])
@token_required
def get_sales_summary():
    from datetime import timedelta
    from dateutil.relativedelta import relativedelta

    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    period = request.args.get('period', 'month')  # day, week, month

    if start_date:
        start_date = datetime.fromisoformat(start_date)
    if end_date:
        end_date = datetime.fromisoformat(end_date)

    try:
        # 当前周期统计
        current_summary = SalesRecord.get_total_sales(start_date=start_date, end_date=end_date)

        # 计算上一周期
        if end_date and start_date:
            period_delta = end_date - start_date
            prev_end = start_date - timedelta(days=1)
            prev_start = prev_end - period_delta
        elif end_date:
            period_delta = timedelta(days=30)
            prev_end = end_date - timedelta(days=1)
            prev_start = prev_end - period_delta
        elif start_date:
            period_delta = timedelta(days=30)
            prev_start = start_date - period_delta
            prev_end = start_date - timedelta(days=1)
        else:
            # 默认: 当前月 vs 上月
            today = datetime.now()
            current_start = today.replace(day=1)
            prev_start = (current_start - relativedelta(months=1))
            prev_end = current_start - timedelta(days=1)
            period_delta = relativedelta(months=1)

        # 上一周期统计
        prev_summary = SalesRecord.get_total_sales(start_date=prev_start, end_date=prev_end)

        # 计算环比
        def calc_growth(current, prev):
            if prev == 0 or prev is None:
                return 100.0 if current > 0 else 0.0
            return round(((current - prev) / prev) * 100, 2)

        def calc_ratio(current, prev):
            if prev == 0 or prev is None:
                return 1.0 if current > 0 else 0.0
            return round(current / prev, 2)

        growth = {
            'quantity_growth': calc_growth(current_summary.get('total_quantity', 0), prev_summary.get('total_quantity', 0)),
            'amount_growth': calc_growth(current_summary.get('total_amount', 0), prev_summary.get('total_amount', 0)),
            'order_count_growth': calc_growth(current_summary.get('order_count', 0), prev_summary.get('order_count', 0)),
            'quantity_ratio': calc_ratio(current_summary.get('total_quantity', 0), prev_summary.get('total_quantity', 0)),
            'amount_ratio': calc_ratio(current_summary.get('total_amount', 0), prev_summary.get('total_amount', 0)),
            'order_count_ratio': calc_ratio(current_summary.get('order_count', 0), prev_summary.get('order_count', 0))
        }

        result = {
            **current_summary,
            'growth': growth,
            'period': {
                'start': start_date.isoformat() if start_date else None,
                'end': end_date.isoformat() if end_date else None,
                'prev_start': prev_start.isoformat() if prev_start else None,
                'prev_end': prev_end.isoformat() if prev_end else None
            }
        }

        return APIResponse.success(result, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@sales_bp.route('/by-period/<product_code>', methods=['GET'])
@token_required
def get_sales_by_period(product_code):
    try:
        sales_data = SalesRecord.get_sales_by_period(product_code)
        return APIResponse.success({
            'product_code': product_code,
            'sales_data': sales_data
        }, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@sales_bp.route('/trend', methods=['GET'])
@token_required
def get_sales_trend():
    """
    获取销售趋势数据，按日期聚合
    支持参数:
    - period: day/month/year (默认 day)
    - start_date: 开始日期 (YYYY-MM-DD)
    - end_date: 结束日期 (YYYY-MM-DD)
    - warehouse_id: 仓库ID (可选)
    - include_forecast: 是否包含预测数据 (默认 true)
    - forecast_days: 预测天数 (默认 7)
    """
    from app.services.trend_service import TrendService

    period = request.args.get('period', 'day')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')
    warehouse_id = request.args.get('warehouse_id')
    include_forecast = request.args.get('include_forecast', 'true').lower() == 'true'
    forecast_days = int(request.args.get('forecast_days', 7))

    try:
        trend_data = TrendService.get_sales_trend(
            period=period,
            start_date=start_date,
            end_date=end_date,
            warehouse_id=warehouse_id
        )

        # 如果需要预测数据，添加预测
        if include_forecast:
            forecast_data = TrendService.get_sales_forecast(
                period=period,
                start_date=start_date,
                end_date=end_date,
                warehouse_id=warehouse_id,
                forecast_days=forecast_days
            )
            trend_data['forecast_dates'] = forecast_data.get('dates', [])
            trend_data['forecast_sales'] = forecast_data.get('sales', [])
            trend_data['forecast_amounts'] = forecast_data.get('amounts', [])
            trend_data['forecast_days'] = forecast_data.get('forecast_days', forecast_days)
            trend_data['has_forecast'] = True
        else:
            trend_data['has_forecast'] = False

        return APIResponse.success(trend_data, message='获取销售趋势成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)
