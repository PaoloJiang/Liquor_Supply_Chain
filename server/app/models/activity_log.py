from datetime import datetime
from app.utils.db import get_db
from app.utils.validators import serialize_doc

class ActivityLog:
    ACTION_TYPES = [
        'create', 'update', 'delete', 'login', 'logout',
        'import', 'export', 'view', 'approve', 'reject'
    ]

    LOG_LEVELS = ['INFO', 'WARNING', 'ERROR', 'DEBUG']

    ACTION_TO_LEVEL = {
        'login': 'INFO',
        'logout': 'INFO',
        'create': 'INFO',
        'view': 'INFO',
        'export': 'INFO',
        'update': 'INFO',
        'approve': 'INFO',
        'delete': 'WARNING',
        'reject': 'WARNING',
        'import': 'INFO',
        'login_failed': 'ERROR',
        'unauthorized': 'ERROR',
        'forbidden': 'ERROR'
    }

    @staticmethod
    def create(user_id, username, action, resource_type, resource_id=None, details=None, ip_address=None, level=None):
        if level is None:
            level = ActivityLog.ACTION_TO_LEVEL.get(action, 'INFO')
        db = get_db()
        log = {
            'user_id': str(user_id) if user_id else None,
            'username': username,
            'action': action,
            'level': level,
            'resource_type': resource_type,
            'resource_id': str(resource_id) if resource_id else None,
            'details': details or {},
            'ip_address': ip_address,
            'created_at': datetime.utcnow()
        }
        result = db.activity_logs.insert_one(log)
        log['_id'] = result.inserted_id
        return serialize_doc(log)

    @staticmethod
    def find_all(skip=0, limit=50, user_id=None, action=None, resource_type=None, start_date=None, end_date=None, level=None):
        db = get_db()
        query = {}
        if user_id:
            query['user_id'] = user_id
        if action:
            query['action'] = action
        if resource_type:
            query['resource_type'] = resource_type
        if level:
            query['level'] = level
        if start_date or end_date:
            query['created_at'] = {}
            if start_date:
                query['created_at']['$gte'] = start_date
            if end_date:
                query['created_at']['$lte'] = end_date

        logs = list(
            db.activity_logs.find(query)
            .sort('created_at', -1)
            .skip(skip)
            .limit(limit)
        )
        return serialize_doc(logs)

    @staticmethod
    def count(user_id=None, action=None, resource_type=None, level=None):
        db = get_db()
        query = {}
        if user_id:
            query['user_id'] = user_id
        if action:
            query['action'] = action
        if resource_type:
            query['resource_type'] = resource_type
        if level:
            query['level'] = level
        return db.activity_logs.count_documents(query)

    @staticmethod
    def get_recent_by_user(user_id, limit=10):
        db = get_db()
        logs = list(
            db.activity_logs.find({'user_id': str(user_id)})
            .sort('created_at', -1)
            .limit(limit)
        )
        return serialize_doc(logs)

    @staticmethod
    def get_stats():
        db = get_db()
        by_level = {}
        for level in ActivityLog.LOG_LEVELS:
            by_level[level] = db.activity_logs.count_documents({'level': level})

        by_action = {}
        for action in ActivityLog.ACTION_TYPES:
            by_action[action] = db.activity_logs.count_documents({'action': action})

        return {
            'by_level': by_level,
            'by_action': by_action
        }
