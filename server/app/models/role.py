from datetime import datetime
from bson import ObjectId
from app.utils.db import get_db
from app.utils.validators import serialize_doc


class Permission:
    VIEW = 'view'
    CREATE = 'create'
    UPDATE = 'update'
    DELETE = 'delete'
    EXPORT = 'export'
    IMPORT = 'import'
    APPROVE = 'approve'
    ADMIN = 'admin'


class Resource:
    USERS = 'users'
    ROLES = 'roles'
    PRODUCTS = 'products'
    INVENTORY = 'inventory'
    SALES = 'sales'
    PURCHASES = 'purchases'
    WAREHOUSES = 'warehouses'
    SUPPLIERS = 'suppliers'
    CUSTOMERS = 'customers'
    TRANSFERS = 'transfers'
    REPORTS = 'reports'
    SETTINGS = 'settings'
    ML = 'ml'


ROLE_PERMISSIONS = {
    'admin': {
        Resource.USERS: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE, Permission.ADMIN],
        Resource.ROLES: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE, Permission.ADMIN],
        Resource.PRODUCTS: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE, Permission.IMPORT, Permission.EXPORT],
        Resource.INVENTORY: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE, Permission.IMPORT, Permission.EXPORT],
        Resource.SALES: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE, Permission.IMPORT, Permission.EXPORT],
        Resource.PURCHASES: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE, Permission.IMPORT, Permission.EXPORT],
        Resource.WAREHOUSES: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE],
        Resource.SUPPLIERS: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE],
        Resource.CUSTOMERS: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE],
        Resource.TRANSFERS: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE, Permission.APPROVE],
        Resource.REPORTS: [Permission.VIEW, Permission.EXPORT],
        Resource.SETTINGS: [Permission.VIEW, Permission.UPDATE, Permission.ADMIN],
        Resource.ML: [Permission.VIEW, Permission.CREATE, Permission.UPDATE, Permission.DELETE],
    },
    'operator': {
        Resource.USERS: [Permission.VIEW],
        Resource.ROLES: [Permission.VIEW],
        Resource.PRODUCTS: [Permission.VIEW, Permission.CREATE, Permission.UPDATE],
        Resource.INVENTORY: [Permission.VIEW, Permission.CREATE, Permission.UPDATE],
        Resource.SALES: [Permission.VIEW, Permission.CREATE],
        Resource.PURCHASES: [Permission.VIEW, Permission.CREATE, Permission.UPDATE],
        Resource.WAREHOUSES: [Permission.VIEW, Permission.CREATE, Permission.UPDATE],
        Resource.SUPPLIERS: [Permission.VIEW, Permission.CREATE, Permission.UPDATE],
        Resource.CUSTOMERS: [Permission.VIEW, Permission.CREATE, Permission.UPDATE],
        Resource.TRANSFERS: [Permission.VIEW, Permission.CREATE, Permission.APPROVE],
        Resource.REPORTS: [Permission.VIEW, Permission.EXPORT],
        Resource.SETTINGS: [Permission.VIEW],
        Resource.ML: [Permission.VIEW],
    },
    'staff': {
        Resource.USERS: [Permission.VIEW],
        Resource.ROLES: [Permission.VIEW],
        Resource.PRODUCTS: [Permission.VIEW],
        Resource.INVENTORY: [Permission.VIEW, Permission.CREATE],
        Resource.SALES: [Permission.VIEW, Permission.CREATE],
        Resource.PURCHASES: [Permission.VIEW],
        Resource.WAREHOUSES: [Permission.VIEW],
        Resource.SUPPLIERS: [Permission.VIEW],
        Resource.CUSTOMERS: [Permission.VIEW],
        Resource.TRANSFERS: [Permission.VIEW],
        Resource.REPORTS: [Permission.VIEW],
        Resource.SETTINGS: [],
        Resource.ML: [Permission.VIEW],
    },
    'readonly': {
        Resource.USERS: [Permission.VIEW],
        Resource.ROLES: [Permission.VIEW],
        Resource.PRODUCTS: [Permission.VIEW],
        Resource.INVENTORY: [Permission.VIEW],
        Resource.SALES: [Permission.VIEW],
        Resource.PURCHASES: [Permission.VIEW],
        Resource.WAREHOUSES: [Permission.VIEW],
        Resource.SUPPLIERS: [Permission.VIEW],
        Resource.CUSTOMERS: [Permission.VIEW],
        Resource.TRANSFERS: [Permission.VIEW],
        Resource.REPORTS: [Permission.VIEW],
        Resource.SETTINGS: [],
        Resource.ML: [Permission.VIEW],
    },
}

ROLE_DESCRIPTIONS = {
    'admin': '管理员 - 拥有系统所有权限',
    'operator': '运营人员 - 可进行日常业务操作',
    'staff': '普通用户 - 可查看和记录业务数据',
    'readonly': '只读用户 - 仅可查看数据',
}


class Role:
    ROLES = list(ROLE_PERMISSIONS.keys())

    @staticmethod
    def get_default_roles():
        return [
            {
                'name': role_name,
                'description': ROLE_DESCRIPTIONS.get(role_name, ''),
                'permissions': ROLE_PERMISSIONS.get(role_name, {}),
                'is_system': True,
                'created_at': datetime.utcnow().isoformat()
            }
            for role_name in Role.ROLES
        ]

    @staticmethod
    def get_permissions(role_name):
        return ROLE_PERMISSIONS.get(role_name, {})

    @staticmethod
    def has_permission(role_name, resource, permission):
        role_perms = ROLE_PERMISSIONS.get(role_name, {})
        resource_perms = role_perms.get(resource, [])
        return permission in resource_perms or Permission.ADMIN in resource_perms

    @staticmethod
    def get_all_resources():
        return [
            Resource.USERS, Resource.ROLES, Resource.PRODUCTS,
            Resource.INVENTORY, Resource.SALES, Resource.PURCHASES,
            Resource.WAREHOUSES, Resource.SUPPLIERS, Resource.CUSTOMERS,
            Resource.TRANSFERS, Resource.REPORTS, Resource.SETTINGS, Resource.ML
        ]

    @staticmethod
    def get_all_permissions():
        return [
            Permission.VIEW, Permission.CREATE, Permission.UPDATE,
            Permission.DELETE, Permission.EXPORT, Permission.IMPORT,
            Permission.APPROVE, Permission.ADMIN
        ]
