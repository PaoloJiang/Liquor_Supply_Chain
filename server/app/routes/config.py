from flask import Blueprint, request, jsonify
from app.services.config_service import ConfigService
from app.utils.decorators import token_required, admin_required

config_bp = Blueprint('config', __name__)

@config_bp.route('/', methods=['GET'])
@token_required
def get_all_configs():
    try:
        configs = ConfigService.get_all_configs()
        defaults = ConfigService.get_defaults()
        metadata = ConfigService.get_config_metadata()

        return jsonify({
            'configs': configs,
            'defaults': defaults,
            'metadata': metadata
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/', methods=['PUT'])
@admin_required
def update_configs():
    try:
        data = request.get_json()
        if not data:
            return jsonify({'error': 'No data provided'}), 400

        updated_configs = ConfigService.update_configs(data)

        return jsonify({
            'message': 'Configuration updated successfully',
            'configs': updated_configs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/reset', methods=['POST'])
@admin_required
def reset_configs():
    try:
        default_configs = ConfigService.reset_configs()

        return jsonify({
            'message': 'Configuration reset to defaults',
            'configs': default_configs
        })
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/defaults', methods=['GET'])
@token_required
def get_defaults():
    try:
        defaults = ConfigService.get_defaults()
        return jsonify({'defaults': defaults})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/metadata', methods=['GET'])
@token_required
def get_metadata():
    try:
        metadata = ConfigService.get_config_metadata()
        return jsonify({'metadata': metadata})
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/ml-params', methods=['GET'])
@token_required
def get_ml_params():
    try:
        params = ConfigService.get_ml_params()
        return jsonify(params)
    except Exception as e:
        return jsonify({'error': str(e)}), 500

@config_bp.route('/replenishment-params', methods=['GET'])
@token_required
def get_replenishment_params():
    try:
        params = ConfigService.get_replenishment_params()
        return jsonify(params)
    except Exception as e:
        return jsonify({'error': str(e)}), 500
