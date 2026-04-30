from flask import Blueprint, request, jsonify, send_file
from werkzeug.utils import secure_filename
from datetime import datetime
from io import BytesIO
import tempfile
import os
from app.services.export_service import ExportService
from app.services.data_service import DataService
from app.utils.decorators import token_required
from app.models.activity_log import ActivityLog
from app.utils.api_response import APIResponse

data_bp = Blueprint('data', __name__)

def get_temp_path(filename):
    return os.path.join(tempfile.gettempdir(), filename)

@data_bp.route('/export/csv/<data_type>', methods=['GET'])
@token_required
def export_csv(data_type):
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if start_date:
        start_date = datetime.fromisoformat(start_date)
    if end_date:
        end_date = datetime.fromisoformat(end_date)

    if data_type == 'products':
        content = ExportService.export_products_csv()
        filename = f'products_{datetime.now().strftime("%Y%m%d")}.csv'
    elif data_type == 'sales':
        content = ExportService.export_sales_csv(start_date, end_date)
        filename = f'sales_{datetime.now().strftime("%Y%m%d")}.csv'
    elif data_type == 'inventory':
        content = ExportService.export_inventory_csv()
        filename = f'inventory_{datetime.now().strftime("%Y%m%d")}.csv'
    elif data_type == 'forecasts':
        content = ExportService.export_forecasts_csv()
        filename = f'forecasts_{datetime.now().strftime("%Y%m%d")}.csv'
    else:
        return jsonify({'error': 'Invalid data type'}), 400

    if not content:
        return jsonify({'error': 'No data to export'}), 404

    return send_file(
        BytesIO(content.encode('utf-8')),
        mimetype='text/csv',
        as_attachment=True,
        download_name=filename
    )

@data_bp.route('/export/excel/<data_type>', methods=['GET'])
@token_required
def export_excel(data_type):
    content = ExportService.export_to_excel(data_type)

    if not content:
        return jsonify({'error': 'No data to export'}), 404

    filename = f'{data_type}_{datetime.now().strftime("%Y%m%d")}.xlsx'

    return send_file(
        BytesIO(content),
        mimetype='application/vnd.openxmlformats-officedocument.spreadsheetml.sheet',
        as_attachment=True,
        download_name=filename
    )

@data_bp.route('/import/products', methods=['POST'])
@token_required
def import_products():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Only CSV files are supported'}), 400

    try:
        file_path = get_temp_path(secure_filename(file.filename))
        file.save(file_path)

        result = DataService.import_products_from_csv(file_path)

        os.remove(file_path)

        ActivityLog.create(
            user_id=request.user.get('user_id'),
            action='import',
            resource_type='product',
            resource_id=None,
            details=f"导入商品: {result['imported']}/{result['total']} 条",
            ip_address=request.remote_addr
        )

        return jsonify({
            'message': 'Products imported successfully',
            'result': result
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@data_bp.route('/import/sales', methods=['POST'])
@token_required
def import_sales():
    if 'file' not in request.files:
        return jsonify({'error': 'No file provided'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'No file selected'}), 400

    if not file.filename.endswith('.csv'):
        return jsonify({'error': 'Only CSV files are supported'}), 400

    try:
        file_path = get_temp_path(secure_filename(file.filename))
        file.save(file_path)

        result = DataService.import_sales_from_csv(file_path)

        os.remove(file_path)

        ActivityLog.create(
            user_id=request.user.get('user_id'),
            action='import',
            resource_type='sales',
            resource_id=None,
            details=f"导入销售: {result['imported']}/{result['total']} 条",
            ip_address=request.remote_addr
        )

        return jsonify({
            'message': 'Sales imported successfully',
            'result': result
        }), 201
    except Exception as e:
        return jsonify({'error': str(e)}), 400

@data_bp.route('/import/history', methods=['GET'])
@token_required
def get_import_history():
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 20))

    logs = ActivityLog.find_all(
        skip=skip, limit=limit, action='import'
    )
    total = ActivityLog.count(action='import')

    history = []
    for log in logs:
        history.append({
            'type': log.get('resource_type'),
            'filename': log.get('details', ''),
            'total': int(log.get('details', '0').split('/')[-1].replace(' 条', '')) if '/' in log.get('details', '') else 0,
            'imported': int(log.get('details', '0').split('/')[0].replace('导入商品: ', '').replace('导入销售: ', '')) if '/' in log.get('details', '') else 0,
            'status': 'success' if log.get('action') == 'import' else 'failed',
            'created_at': log.get('created_at')
        })

    return jsonify({'history': history, 'total': total}), 200
