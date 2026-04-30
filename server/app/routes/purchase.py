from datetime import datetime
from flask import Blueprint, request, jsonify
from app.services.purchase_order_service import PurchaseOrderService
from app.utils.decorators import token_required, admin_required
from app.utils.db import get_db

purchase_bp = Blueprint('purchase', __name__)

@purchase_bp.route('/', methods=['GET'])
@token_required
def get_purchase_orders():
    try:
        skip = int(request.args.get('skip', 0))
        limit = int(request.args.get('limit', 50))
        status = request.args.get('status')
        supplier_id = request.args.get('supplier_id')
        warehouse_id = request.args.get('warehouse_id')

        service = PurchaseOrderService()
        orders = service.get_all(
            skip=skip,
            limit=limit,
            status=status,
            supplier_id=supplier_id,
            warehouse_id=warehouse_id
        )
        total = service.count(status=status, supplier_id=supplier_id, warehouse_id=warehouse_id)

        return jsonify({
            'orders': orders,
            'total': total
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<order_id>', methods=['GET'])
@token_required
def get_purchase_order(order_id):
    try:
        service = PurchaseOrderService()
        order = service.get_by_id(order_id)

        if not order:
            return jsonify({'error': 'Purchase order not found'}), 404

        return jsonify(order)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/', methods=['POST'])
@token_required
def create_purchase_order():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        required_fields = ['supplier_id', 'warehouse_id', 'items']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'Missing required field: {field}'}), 400

        if not data['items']:
            return jsonify({'error': 'Items cannot be empty'}), 400

        service = PurchaseOrderService()
        order = service.create(
            supplier_id=data['supplier_id'],
            warehouse_id=data['warehouse_id'],
            items=data['items'],
            notes=data.get('notes', ''),
            created_by=data.get('created_by', '')
        )

        return jsonify(order), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<order_id>', methods=['PUT'])
@token_required
def update_purchase_order(order_id):
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        service = PurchaseOrderService()
        order = service.update(order_id, data)

        if not order:
            return jsonify({'error': 'Purchase order not found'}), 404

        return jsonify(order)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<order_id>/confirm', methods=['POST'])
@token_required
def confirm_purchase_order(order_id):
    try:
        service = PurchaseOrderService()
        order = service.confirm(order_id)

        if not order:
            return jsonify({'error': 'Purchase order not found'}), 404

        return jsonify(order)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<order_id>/cancel', methods=['POST'])
@token_required
def cancel_purchase_order(order_id):
    try:
        data = request.get_json() or {}
        reason = data.get('reason', '')

        service = PurchaseOrderService()
        order = service.cancel(order_id, reason)

        if not order:
            return jsonify({'error': 'Purchase order not found'}), 404

        return jsonify(order)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<order_id>/receive', methods=['POST'])
@token_required
def receive_purchase_order(order_id):
    try:
        data = request.get_json()
        if not data or 'items' not in data:
            return jsonify({'error': 'Missing items for receiving'}), 400

        service = PurchaseOrderService()
        order = service.receive(order_id, data['items'])

        if not order:
            return jsonify({'error': 'Purchase order not found'}), 404

        if data.get('update_inventory', True):
            db = get_db()
            inventory_collection = db.inventory

            for received_item in data['items']:
                product_code = received_item.get('product_code')
                quantity = received_item.get('quantity', 0)

                if product_code and quantity > 0:
                    inventory_collection.update_one(
                        {
                            'warehouse_id': order['warehouse_id'],
                            'product_code': product_code
                        },
                        {
                            '$inc': {'current_stock': quantity},
                            '$set': {'updated_at': datetime.utcnow()}
                        },
                        upsert=True
                    )

        return jsonify(order)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/<order_id>', methods=['DELETE'])
@admin_required
def delete_purchase_order(order_id):
    try:
        service = PurchaseOrderService()
        success = service.delete(order_id)

        if not success:
            return jsonify({'error': 'Purchase order not found'}), 404

        return jsonify({'message': 'Purchase order deleted successfully'})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@purchase_bp.route('/from-suggestion', methods=['POST'])
@token_required
def create_from_suggestion():
    try:
        data = request.get_json()
        if not data or 'suggestion' not in data:
            return jsonify({'error': 'Missing suggestion data'}), 400

        suggestion = data['suggestion']
        warehouse_id = data.get('warehouse_id')

        if not warehouse_id:
            return jsonify({'error': 'Missing warehouse_id'}), 400

        order_data = PurchaseOrderService.from_replenishment_suggestion(suggestion, warehouse_id)

        service = PurchaseOrderService()
        order = service.create(
            supplier_id='',
            warehouse_id=warehouse_id,
            items=order_data['items'],
            notes=order_data['notes'],
            created_by=data.get('created_by', '')
        )

        return jsonify(order), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 500
