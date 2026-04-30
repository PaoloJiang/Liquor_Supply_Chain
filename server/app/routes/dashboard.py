from flask import Blueprint, request
from datetime import datetime, timedelta
from app.utils.db import get_db
from app.utils.decorators import token_required
from app.utils.api_response import APIResponse

dashboard_bp = Blueprint('dashboard', __name__)


@dashboard_bp.route('/stats', methods=['GET'])
@token_required
def get_dashboard_stats():
    """Get dashboard statistics"""
    try:
        db = get_db()
        warehouse_id = request.args.get('warehouse_id')

        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        thirty_days_ago = today - timedelta(days=30)

        sales_match = {'sale_date': {'$gte': thirty_days_ago}}
        if warehouse_id:
            sales_match['warehouse_id'] = warehouse_id

        # Total sales and orders in 30 days
        sales_agg = list(db.sales_records.aggregate([
            {'$match': sales_match},
            {'$group': {
                '_id': None,
                'total_revenue': {'$sum': '$actual_amount'},
                'total_orders': {'$sum': 1},
                'total_quantity': {'$sum': '$quantity'}
            }}
        ]))

        # Today's sales
        today_match = {'sale_date': {'$gte': today}}
        if warehouse_id:
            today_match['warehouse_id'] = warehouse_id

        today_sales = list(db.sales_records.aggregate([
            {'$match': today_match},
            {'$group': {
                '_id': None,
                'today_revenue': {'$sum': '$actual_amount'},
                'today_orders': {'$sum': 1}
            }}
        ]))

        # Counts
        customer_count = db.customers.count_documents({'is_active': True})
        product_count = db.products.count_documents({'is_active': True})

        # Inventory stats
        inventory_match = {'warehouse_id': warehouse_id} if warehouse_id else {}
        inventory_stats = list(db.inventory.aggregate([
            {'$match': inventory_match},
            {'$group': {
                '_id': None,
                'total_products': {'$sum': 1},
                'low_stock_count': {
                    '$sum': {'$cond': [{'$lte': ['$current_stock', '$safety_stock']}, 1, 0]}
                },
                'out_of_stock_count': {
                    '$sum': {'$cond': [{'$eq': ['$current_stock', 0]}, 1, 0]}
                },
                'total_stock_value': {'$sum': {'$multiply': ['$current_stock', {'$ifNull': ['$unit_cost', 0]}]}}
            }}
        ]))

        warehouse_count = db.warehouses.count_documents({})

        total_revenue = sales_agg[0]['total_revenue'] if sales_agg else 0
        total_orders = sales_agg[0]['total_orders'] if sales_agg else 0
        total_quantity = sales_agg[0]['total_quantity'] if sales_agg else 0
        today_revenue = today_sales[0]['today_revenue'] if today_sales else 0
        today_orders = today_sales[0]['today_orders'] if today_sales else 0

        stats = {
            'period': {
                'start_date': thirty_days_ago.isoformat(),
                'end_date': today.isoformat(),
                'days': 30
            },
            'sales': {
                'total_revenue': round(total_revenue, 2),
                'total_orders': total_orders,
                'total_quantity': total_quantity,
                'today_revenue': round(today_revenue, 2),
                'today_orders': today_orders
            },
            'inventory': {
                'total_products': inventory_stats[0]['total_products'] if inventory_stats else 0,
                'low_stock_count': inventory_stats[0]['low_stock_count'] if inventory_stats else 0,
                'out_of_stock_count': inventory_stats[0]['out_of_stock_count'] if inventory_stats else 0,
                'total_stock_value': round(inventory_stats[0]['total_stock_value'], 2) if inventory_stats else 0
            },
            'counts': {
                'customers': customer_count,
                'products': product_count,
                'warehouses': warehouse_count
            }
        }

        return APIResponse.success(stats, message='Query successful')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@dashboard_bp.route('/sales-trend', methods=['GET'])
@token_required
def get_sales_trend():
    """Get sales trend data"""
    try:
        db = get_db()
        warehouse_id = request.args.get('warehouse_id')
        days = int(request.args.get('days', 7))
        product_code = request.args.get('product_code')

        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        start_date = today - timedelta(days=days - 1)

        match_cond = {'sale_date': {'$gte': start_date}}
        if warehouse_id:
            match_cond['warehouse_id'] = warehouse_id
        if product_code:
            match_cond['product_code'] = product_code

        pipeline = [
            {'$match': match_cond},
            {'$group': {
                '_id': {'$dateToString': {'format': '%Y-%m-%d', 'date': '$sale_date'}},
                'revenue': {'$sum': '$actual_amount'},
                'orders': {'$sum': 1},
                'quantity': {'$sum': '$quantity'}
            }},
            {'$sort': {'_id': 1}}
        ]

        trend_data = list(db.sales_records.aggregate(pipeline))

        daily_sales = []
        current_date = start_date
        trend_map = {item['_id']: item for item in trend_data}

        while current_date <= today:
            date_str = current_date.strftime('%Y-%m-%d')
            data = trend_map.get(date_str, {'revenue': 0, 'orders': 0, 'quantity': 0})
            daily_sales.append({
                'date': date_str,
                'revenue': round(data.get('revenue', 0), 2),
                'orders': data.get('orders', 0),
                'quantity': data.get('quantity', 0)
            })
            current_date += timedelta(days=1)

        total_revenue = sum(d['revenue'] for d in daily_sales)
        total_orders = sum(d['orders'] for d in daily_sales)
        avg_daily_revenue = total_revenue / days if days > 0 else 0

        return APIResponse.success({
            'trend': daily_sales,
            'summary': {
                'total_revenue': round(total_revenue, 2),
                'total_orders': total_orders,
                'avg_daily_revenue': round(avg_daily_revenue, 2),
                'days': days
            }
        }, message='Query successful')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@dashboard_bp.route('/inventory-summary', methods=['GET'])
@token_required
def get_inventory_summary():
    """Get inventory summary"""
    try:
        db = get_db()
        warehouse_id = request.args.get('warehouse_id')

        match_cond = {}
        if warehouse_id:
            match_cond['warehouse_id'] = warehouse_id

        # Category distribution
        pipeline = [
            {'$match': match_cond},
            {'$lookup': {
                'from': 'products',
                'localField': 'product_code',
                'foreignField': 'code',
                'as': 'product_info'
            }},
            {'$unwind': {'path': '$product_info', 'preserveNullAndEmptyArrays': True}},
            {'$group': {
                '_id': '$product_info.category',
                'count': {'$sum': 1},
                'total_stock': {'$sum': '$current_stock'},
                'total_value': {'$sum': {'$multiply': ['$current_stock', {'$ifNull': ['$unit_cost', 0]}]}}
            }},
            {'$sort': {'count': -1}}
        ]

        category_data = list(db.inventory.aggregate(pipeline))

        # Status stats
        status_pipeline = [
            {'$match': match_cond},
            {'$group': {
                '_id': None,
                'normal': {'$sum': {'$cond': [{'$gt': ['$current_stock', '$safety_stock']}, 1, 0]}},
                'low': {'$sum': {'$cond': [
                    {'$and': [
                        {'$lte': ['$current_stock', '$safety_stock']},
                        {'$gt': ['$current_stock', 0]}
                    ]}, 1, 0]}},
                'out': {'$sum': {'$cond': [{'$eq': ['$current_stock', 0]}, 1, 0]}},
                'total_quantity': {'$sum': '$current_stock'},
                'total_value': {'$sum': {'$multiply': ['$current_stock', {'$ifNull': ['$unit_cost', 0]}]}}
            }}
        ]

        status_data = list(db.inventory.aggregate(status_pipeline))

        # By warehouse
        warehouse_pipeline = [
            {'$match': match_cond},
            {'$group': {
                '_id': '$warehouse_id',
                'product_count': {'$sum': 1},
                'total_stock': {'$sum': '$current_stock'},
                'low_stock_count': {'$sum': {'$cond': [{'$lte': ['$current_stock', '$safety_stock']}, 1, 0]}}
            }},
            {'$sort': {'total_stock': -1}}
        ]

        warehouse_data = list(db.inventory.aggregate(warehouse_pipeline))

        summary = {
            'total_quantity': status_data[0]['total_quantity'] if status_data else 0,
            'total_value': round(status_data[0]['total_value'], 2) if status_data else 0,
            'status': {
                'normal': status_data[0]['normal'] if status_data else 0,
                'low_stock': status_data[0]['low'] if status_data else 0,
                'out_of_stock': status_data[0]['out'] if status_data else 0
            },
            'categories': [
                {
                    'name': item['_id'] or 'Uncategorized',
                    'count': item['count'],
                    'total_stock': item['total_stock'],
                    'total_value': round(item['total_value'], 2)
                }
                for item in category_data
            ],
            'by_warehouse': [
                {
                    'warehouse_id': item['_id'],
                    'product_count': item['product_count'],
                    'total_stock': item['total_stock'],
                    'low_stock_count': item['low_stock_count']
                }
                for item in warehouse_data
            ]
        }

        return APIResponse.success(summary, message='Query successful')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@dashboard_bp.route('/top-products', methods=['GET'])
@token_required
def get_top_products():
    """Get top selling products"""
    try:
        db = get_db()
        warehouse_id = request.args.get('warehouse_id')
        limit = int(request.args.get('limit', 10))
        days = int(request.args.get('days', 30))

        today = datetime.utcnow().replace(hour=0, minute=0, second=0, microsecond=0)
        start_date = today - timedelta(days=days)

        match_cond = {'sale_date': {'$gte': start_date}}
        if warehouse_id:
            match_cond['warehouse_id'] = warehouse_id

        pipeline = [
            {'$match': match_cond},
            {'$group': {
                '_id': '$product_code',
                'total_quantity': {'$sum': '$quantity'},
                'total_revenue': {'$sum': '$actual_amount'},
                'order_count': {'$sum': 1}
            }},
            {'$sort': {'total_revenue': -1}},
            {'$limit': limit}
        ]

        top_products = list(db.sales_records.aggregate(pipeline))

        product_codes = [p['_id'] for p in top_products]
        products = list(db.products.find({'code': {'$in': product_codes}}))
        product_map = {p['code']: p for p in products}

        result = []
        for i, item in enumerate(top_products):
            product = product_map.get(item['_id'], {})
            result.append({
                'rank': i + 1,
                'product_code': item['_id'],
                'product_name': product.get('name', item['_id']),
                'category': product.get('category', ''),
                'total_quantity': item['total_quantity'],
                'total_revenue': round(item['total_revenue'], 2),
                'order_count': item['order_count']
            })

        return APIResponse.success({
            'products': result,
            'period_days': days,
            'limit': limit
        }, message='Query successful')
    except Exception as e:
        return APIResponse.error(str(e), 500)


@dashboard_bp.route('/recent-orders', methods=['GET'])
@token_required
def get_recent_orders():
    """Get recent orders"""
    try:
        db = get_db()
        warehouse_id = request.args.get('warehouse_id')
        limit = int(request.args.get('limit', 10))

        match_cond = {}
        if warehouse_id:
            match_cond['warehouse_id'] = warehouse_id

        recent_sales = list(db.sales_records.find(match_cond)
                           .sort('sale_date', -1)
                           .limit(limit))

        customer_ids = set(s.get('customer_id') for s in recent_sales if s.get('customer_id'))
        customers = list(db.customers.find({'_id': {'$in': list(customer_ids)}})) if customer_ids else []
        customer_map = {str(c['_id']): c for c in customers}

        product_codes = [s['product_code'] for s in recent_sales]
        products = list(db.products.find({'code': {'$in': product_codes}}))
        product_map = {p['code']: p for p in products}

        result = []
        for item in recent_sales:
            product = product_map.get(item.get('product_code'), {})
            customer = customer_map.get(str(item.get('customer_id')), {})
            result.append({
                'sale_id': str(item.get('_id', '')),
                'product_code': item.get('product_code', ''),
                'product_name': product.get('name', item.get('product_code', '')),
                'quantity': item.get('quantity', 0),
                'actual_amount': round(item.get('actual_amount', 0), 2),
                'customer_name': customer.get('name', item.get('customer_name', 'Walk-in')),
                'warehouse_id': item.get('warehouse_id', ''),
                'sale_date': item.get('sale_date', '').isoformat() if item.get('sale_date') else ''
            })

        return APIResponse.success({
            'orders': result,
            'count': len(result)
        }, message='Query successful')
    except Exception as e:
        return APIResponse.error(str(e), 500)
