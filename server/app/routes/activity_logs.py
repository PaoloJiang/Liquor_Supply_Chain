from flask import Blueprint, request
from datetime import datetime
from app.models.activity_log import ActivityLog
from app.utils.decorators import token_required
from app.utils.api_response import APIResponse

activity_logs_bp = Blueprint('activity_logs', __name__)

@activity_logs_bp.route('/', methods=['GET'])
@token_required
def get_logs():
    skip = int(request.args.get('skip', 0))
    limit = int(request.args.get('limit', 50))
    user_id = request.args.get('user_id')
    action = request.args.get('action')
    resource_type = request.args.get('resource_type')
    level = request.args.get('level')
    start_date = request.args.get('start_date')
    end_date = request.args.get('end_date')

    if start_date:
        start_date = datetime.fromisoformat(start_date)
    if end_date:
        end_date = datetime.fromisoformat(end_date)

    try:
        logs = ActivityLog.find_all(
            skip=skip, limit=limit, user_id=user_id, action=action,
            resource_type=resource_type, start_date=start_date, end_date=end_date,
            level=level
        )
        total = ActivityLog.count(user_id=user_id, action=action, resource_type=resource_type, level=level)

        return APIResponse.paginated_v2(
            items=logs,
            total=total,
            skip=skip,
            limit=limit,
            message='查询成功'
        )
    except Exception as e:
        return APIResponse.error(str(e), 500)

@activity_logs_bp.route('/user/<user_id>', methods=['GET'])
@token_required
def get_user_logs(user_id):
    limit = int(request.args.get('limit', 10))
    try:
        logs = ActivityLog.get_recent_by_user(user_id, limit=limit)
        return APIResponse.success({'logs': logs}, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)

@activity_logs_bp.route('/stats', methods=['GET'])
@token_required
def get_stats():
    try:
        stats = ActivityLog.get_stats()
        return APIResponse.success(stats, message='查询成功')
    except Exception as e:
        return APIResponse.error(str(e), 500)
