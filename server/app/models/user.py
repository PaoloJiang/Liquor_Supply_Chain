from datetime import datetime, timedelta
from bson import ObjectId
from app.utils.db import get_db
from app.utils.validators import serialize_doc
from app.utils.password import hash_password, verify_password


class User:
    DEFAULT_ROLES = ['admin', 'operator', 'staff', 'readonly']

    @staticmethod
    def _hash_password(password):
        """Hash password using bcrypt."""
        return hash_password(password)

    @staticmethod
    def _verify_password(password, password_hash):
        """Verify password using bcrypt."""
        return verify_password(password, password_hash)

    @staticmethod
    def create(username, email, password, role='staff', full_name='', phone='', department='', employee_id=''):
        db = get_db()

        if db.users.find_one({'username': username}):
            raise ValueError('Username already exists')

        if email and db.users.find_one({'email': email}):
            raise ValueError('Email already exists')

        password_hash = User._hash_password(password)

        user = {
            'username': username,
            'email': email,
            'password_hash': password_hash,
            'role': role,
            'full_name': full_name,
            'phone': phone,
            'department': department,
            'employee_id': employee_id,
            'is_active': True,
            'is_verified': False,
            'created_at': datetime.utcnow(),
            'updated_at': datetime.utcnow(),
            'last_login': None,
            'login_count': 0,
            'failed_login_attempts': 0,
            'locked_until': None,
            'password_changed_at': datetime.utcnow(),
            'avatar_url': '',
            'notes': ''
        }

        result = db.users.insert_one(user)
        user['_id'] = result.inserted_id
        return serialize_doc(user)

    @staticmethod
    def find_by_username(username):
        db = get_db()
        return db.users.find_one({'username': username})

    @staticmethod
    def find_by_id(user_id):
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return None
        return db.users.find_one({'_id': user_id})

    @staticmethod
    def find_by_email(email):
        db = get_db()
        return db.users.find_one({'email': email})

    @staticmethod
    def find_all(skip=0, limit=50, role=None, is_active=None, search=None, sort_by='created_at', sort_order=-1):
        db = get_db()
        query = {}

        if is_active is not None:
            query['is_active'] = is_active

        if role:
            query['role'] = role

        if search:
            # 限制正则表达式长度，防止 ReDoS 攻击
            if len(search) > 50:
                search = search[:50]
            # 使用 ^ 限制匹配起点，减少正则复杂度
            safe_search = search.replace('/', '\\/')
            query['$or'] = [
                {'username': {'$regex': f'^{safe_search}', '$options': 'i'}},
                {'full_name': {'$regex': f'^{safe_search}', '$options': 'i'}},
                {'email': {'$regex': f'^{safe_search}', '$options': 'i'}},
                {'employee_id': {'$regex': f'^{safe_search}', '$options': 'i'}}
            ]

        users = list(db.users.find(query).skip(skip).limit(limit).sort(sort_by, sort_order))
        return serialize_doc(users)

    @staticmethod
    def count(role=None, is_active=None, search=None):
        db = get_db()
        query = {}

        if is_active is not None:
            query['is_active'] = is_active

        if role:
            query['role'] = role

        if search:
            # 限制正则表达式长度，防止 ReDoS 攻击
            if len(search) > 50:
                search = search[:50]
            # 使用 ^ 限制匹配起点，减少正则复杂度
            safe_search = search.replace('/', '\\/')
            query['$or'] = [
                {'username': {'$regex': f'^{safe_search}', '$options': 'i'}},
                {'full_name': {'$regex': f'^{safe_search}', '$options': 'i'}},
                {'email': {'$regex': f'^{safe_search}', '$options': 'i'}},
                {'employee_id': {'$regex': f'^{safe_search}', '$options': 'i'}}
            ]

        return db.users.count_documents(query)

    @staticmethod
    def update(user_id, data):
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return None

        if '_id' in data:
            del data['_id']
        if 'password_hash' in data:
            del data['password_hash']

        data['updated_at'] = datetime.utcnow()
        db.users.update_one({'_id': user_id}, {'$set': data})
        return User.find_by_id(user_id)

    @staticmethod
    def update_password(user_id, new_password):
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return False

        password_hash = User._hash_password(new_password)
        db.users.update_one(
            {'_id': user_id},
            {'$set': {
                'password_hash': password_hash,
                'password_changed_at': datetime.utcnow(),
                'updated_at': datetime.utcnow()
            }}
        )
        return True

    @staticmethod
    def reset_password(user_id, new_password):
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return False

        password_hash = User._hash_password(new_password)
        db.users.update_one(
            {'_id': user_id},
            {'$set': {
                'password_hash': password_hash,
                'password_changed_at': datetime.utcnow(),
                'updated_at': datetime.utcnow(),
                'failed_login_attempts': 0
            }}
        )
        return True

    @staticmethod
    def update_login_info(user_id):
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return

        db.users.update_one(
            {'_id': user_id},
            {
                '$set': {
                    'last_login': datetime.utcnow()
                },
                '$inc': {'login_count': 1, 'failed_login_attempts': 0}
            }
        )

    @staticmethod
    def increment_failed_login(user_id):
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return

        db.users.update_one(
            {'_id': user_id},
            {'$inc': {'failed_login_attempts': 1}}
        )

    @staticmethod
    def is_locked(user_id):
        """检查用户账户是否被锁定"""
        user = User.find_by_id(user_id)
        if not user:
            return False

        locked_until = user.get('locked_until')
        if not locked_until:
            return False

        if datetime.utcnow() < locked_until:
            return True

        # 锁定已过期，自动解锁
        User.unlock_account(user_id)
        return False

    @staticmethod
    def lock_account(user_id, duration_minutes=30):
        """锁定用户账户"""
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return False

        locked_until = datetime.utcnow() + timedelta(minutes=duration_minutes)

        db.users.update_one(
            {'_id': user_id},
            {'$set': {
                'locked_until': locked_until,
                'updated_at': datetime.utcnow()
            }}
        )
        return True

    @staticmethod
    def unlock_account(user_id):
        """解锁用户账户"""
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return False

        db.users.update_one(
            {'_id': user_id},
            {'$set': {
                'locked_until': None,
                'failed_login_attempts': 0,
                'updated_at': datetime.utcnow()
            }}
        )
        return True

    @staticmethod
    def reset_failed_attempts(user_id):
        """重置失败登录尝试次数"""
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return

        db.users.update_one(
            {'_id': user_id},
            {'$set': {
                'failed_login_attempts': 0,
                'locked_until': None
            }}
        )

    @staticmethod
    def delete(user_id):
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return

        db.users.update_one(
            {'_id': user_id},
            {'$set': {'is_active': False, 'updated_at': datetime.utcnow()}}
        )

    @staticmethod
    def verify_password(username, password):
        user = User.find_by_username(username)
        if not user:
            return None

        if not user.get('is_active', True):
            return None

        if User._verify_password(password, user['password_hash']):
            User.update_login_info(user['_id'])
            return user

        User.increment_failed_login(user['_id'])
        return None

    @staticmethod
    def change_password(user_id, old_password, new_password):
        user = User.find_by_id(user_id)
        if not user:
            return False, 'User not found'

        if not User._verify_password(old_password, user['password_hash']):
            return False, 'Current password is incorrect'

        User.update_password(user_id, new_password)
        return True, 'Password changed successfully'

    @staticmethod
    def get_login_history(user_id, limit=20):
        db = get_db()
        try:
            if isinstance(user_id, str):
                user_id = ObjectId(user_id)
        except:
            return []

        logs = list(db.activity_logs.find({
            'user_id': str(user_id),
            'action': {'$in': ['login', 'logout']}
        }).sort('created_at', -1).limit(limit))

        return serialize_doc(logs)
