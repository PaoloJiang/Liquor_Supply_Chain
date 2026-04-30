from flask import Blueprint, request, jsonify
from app.services.transfer_service import TransferService
from app.services.inventory_service import InventoryService
from app.utils.decorators import token_required

transfer_bp = Blueprint('transfers', __name__)

@transfer_bp.route('', methods=['GET'])
@token_required
def get_transfers():
    try:
        page = int(request.args.get('page', 1))
        limit = int(request.args.get('limit', 50))
        status = request.args.get('status')
        from_warehouse_id = request.args.get('from_warehouse_id')
        to_warehouse_id = request.args.get('to_warehouse_id')
        product_code = request.args.get('product_code')

        skip = (page - 1) * limit
        result = TransferService.get_transfer_list(
            skip=skip,
            limit=limit,
            status=status,
            from_warehouse_id=from_warehouse_id,
            to_warehouse_id=to_warehouse_id,
            product_code=product_code
        )

        return jsonify({
            'transfers': result['transfers'],
            'total': result['total'],
            'page': page,
            'limit': limit
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transfer_bp.route('/<transfer_id>', methods=['GET'])
@token_required
def get_transfer(transfer_id):
    try:
        transfer = TransferService.get_transfer_by_id(transfer_id)
        if not transfer:
            return jsonify({'error': 'Transfer not found'}), 404
        return jsonify(transfer)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transfer_bp.route('', methods=['POST'])
@token_required
def create_transfer():
    try:
        data = request.get_json()

        if not data.get('from_warehouse_id'):
            return jsonify({'error': 'Source warehouse is required'}), 400
        if not data.get('to_warehouse_id'):
            return jsonify({'error': 'Destination warehouse is required'}), 400
        if not data.get('product_code'):
            return jsonify({'error': 'Product code is required'}), 400
        if not data.get('quantity') or int(data['quantity']) <= 0:
            return jsonify({'error': 'Valid quantity is required'}), 400

        transfer = TransferService.create_transfer(
            from_warehouse_id=data['from_warehouse_id'],
            to_warehouse_id=data['to_warehouse_id'],
            product_code=data['product_code'],
            quantity=int(data['quantity']),
            unit_cost=data.get('unit_cost', 0),
            operator_id=data.get('operator_id'),
            operator_name=data.get('operator_name', ''),
            expected_date=data.get('expected_date'),
            remarks=data.get('remarks', '')
        )

        return jsonify(transfer), 201
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transfer_bp.route('/<transfer_id>/ship', methods=['POST'])
@token_required
def ship_transfer(transfer_id):
    try:
        data = request.get_json() or {}
        transfer = TransferService.ship_transfer(
            transfer_id=transfer_id,
            operator_name=data.get('operator_name', '')
        )
        return jsonify(transfer)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transfer_bp.route('/<transfer_id>/receive', methods=['POST'])
@token_required
def receive_transfer(transfer_id):
    try:
        data = request.get_json() or {}
        transfer = TransferService.receive_transfer(
            transfer_id=transfer_id,
            operator_name=data.get('operator_name', '')
        )
        return jsonify(transfer)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@transfer_bp.route('/<transfer_id>/cancel', methods=['POST'])
@token_required
def cancel_transfer(transfer_id):
    try:
        data = request.get_json() or {}
        transfer = TransferService.cancel_transfer(
            transfer_id=transfer_id,
            reason=data.get('reason', ''),
            operator_name=data.get('operator_name', '')
        )
        return jsonify(transfer)
    except ValueError as e:
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        return jsonify({'error': str(e)}), 500
