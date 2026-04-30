import { defineStore } from 'pinia'
import { getToken, getUser, setUser, removeToken } from '@/utils/auth'

const ROLE_PERMISSIONS = {
  admin: {
    users: ['view', 'create', 'update', 'delete', 'admin'],
    roles: ['view', 'create', 'update', 'delete', 'admin'],
    products: ['view', 'create', 'update', 'delete', 'import', 'export'],
    inventory: ['view', 'create', 'update', 'delete', 'import', 'export'],
    sales: ['view', 'create', 'update', 'delete', 'import', 'export'],
    purchases: ['view', 'create', 'update', 'delete', 'import', 'export'],
    warehouses: ['view', 'create', 'update', 'delete'],
    suppliers: ['view', 'create', 'update', 'delete'],
    customers: ['view', 'create', 'update', 'delete'],
    transfers: ['view', 'create', 'update', 'delete', 'approve'],
    reports: ['view', 'export'],
    settings: ['view', 'update', 'admin'],
    ml: ['view', 'create', 'update', 'delete']
  },
  operator: {
    users: ['view'],
    roles: ['view'],
    products: ['view', 'create', 'update'],
    inventory: ['view', 'create', 'update'],
    sales: ['view', 'create'],
    purchases: ['view', 'create', 'update'],
    warehouses: ['view', 'create', 'update'],
    suppliers: ['view', 'create', 'update'],
    customers: ['view', 'create', 'update'],
    transfers: ['view', 'create', 'approve'],
    reports: ['view', 'export'],
    settings: ['view'],
    ml: ['view']
  },
  staff: {
    users: ['view'],
    roles: ['view'],
    products: ['view'],
    inventory: ['view', 'create'],
    sales: ['view', 'create'],
    purchases: ['view'],
    warehouses: ['view'],
    suppliers: ['view'],
    customers: ['view'],
    transfers: ['view'],
    reports: ['view'],
    settings: [],
    ml: ['view']
  },
  readonly: {
    users: ['view'],
    roles: ['view'],
    products: ['view'],
    inventory: ['view'],
    sales: ['view'],
    purchases: ['view'],
    warehouses: ['view'],
    suppliers: ['view'],
    customers: ['view'],
    transfers: ['view'],
    reports: ['view'],
    settings: [],
    ml: ['view']
  }
}

export const useAuthStore = defineStore('auth', {
  state: () => ({
    token: getToken(),
    user: getUser()
  }),

  getters: {
    isLoggedIn: (state) => !!state.token,
    userRole: (state) => state.user?.role || '',
    username: (state) => state.user?.username || ''
  },

  actions: {
    setToken(token) {
      this.token = token
    },

    setUser(user) {
      this.user = user
      setUser(user)
    },

    login({ token, user }) {
      this.setToken(token)
      this.setUser(user)
    },

    logout() {
      this.token = ''
      this.user = null
      removeToken()
    },

    clearAuth() {
      this.token = ''
      this.user = null
      removeToken()
    },

    hasPermission(resource, permission) {
      const role = this.user?.role || 'readonly'
      const rolePerms = ROLE_PERMISSIONS[role] || {}
      const resourcePerms = rolePerms[resource] || []
      return resourcePerms.includes(permission) || resourcePerms.includes('admin')
    },

    getPermissions() {
      const role = this.user?.role || 'readonly'
      return ROLE_PERMISSIONS[role] || {}
    }
  }
})
