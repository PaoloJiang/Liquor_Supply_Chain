import { createRouter, createWebHistory } from 'vue-router'
import { isLoggedIn } from '@/utils/auth'

const routes = [
  {
    path: '/login',
    name: 'Login',
    component: () => import('@/views/Login.vue'),
    meta: { requiresAuth: false }
  },
  {
    path: '/',
    component: () => import('@/views/Layout.vue'),
    meta: { requiresAuth: true },
    children: [
      {
        path: '',
        name: 'Dashboard',
        component: () => import('@/views/Dashboard.vue')
      },
      {
        path: 'users',
        name: 'UserManagement',
        component: () => import('@/views/user/UserManagement.vue')
      },
      {
        path: 'products',
        name: 'ProductList',
        component: () => import('@/views/product/ProductList.vue')
      },
      {
        path: 'products/new',
        name: 'ProductForm',
        component: () => import('@/views/product/ProductForm.vue')
      },
      {
        path: 'inventory/in',
        name: 'InventoryIn',
        component: () => import('@/views/inventory/InventoryIn.vue')
      },
      {
        path: 'inventory/out',
        name: 'InventoryOut',
        component: () => import('@/views/inventory/InventoryOut.vue')
      },
      {
        path: 'inventory/transfer',
        name: 'InventoryTransfer',
        component: () => import('@/views/inventory/InventoryTransfer.vue')
      },
      {
        path: 'inventory/batch',
        name: 'InventoryBatch',
        component: () => import('@/views/inventory/InventoryBatch.vue')
      },
      {
        path: 'sales',
        name: 'SalesRecords',
        component: () => import('@/views/sales/SalesRecords.vue')
      },
      {
        path: 'suppliers',
        name: 'SupplierManagement',
        component: () => import('@/views/supplier/SupplierManagement.vue')
      },
      {
        path: 'customers',
        name: 'CustomerManagement',
        component: () => import('@/views/customer/CustomerManagement.vue')
      },
      {
        path: 'data',
        name: 'DataImportExport',
        component: () => import('@/views/system/DataImportExport.vue')
      },
      {
        path: 'activity-logs',
        name: 'ActivityLogs',
        component: () => import('@/views/system/ActivityLogs.vue')
      },
      {
        path: 'settings',
        name: 'SystemSettings',
        component: () => import('@/views/system/SystemSettings.vue')
      },
      {
        path: 'warehouses',
        name: 'WarehouseManagement',
        component: () => import('@/views/WarehouseManagement.vue')
      },
      {
        path: 'ml-admin',
        name: 'MLAdmin',
        component: () => import('@/views/MLAdmin.vue')
      },
      {
        path: 'replenishment',
        name: 'Replenishment',
        component: () => import('@/views/Replenishment.vue')
      },
      {
        path: 'profile',
        name: 'Profile',
        component: () => import('@/views/profile/Profile.vue')
      }
    ]
  },
  // 404 兜底 - 必须放在最后
  {
    path: '/:pathMatch(.*)*',
    name: 'NotFound',
    component: () => import('@/views/NotFound.vue'),
    meta: { requiresAuth: false }
  }
]

const router = createRouter({
  history: createWebHistory(),
  routes
})

router.beforeEach((to, from, next) => {
  const requiresAuth = to.matched.some(record => record.meta.requiresAuth)

  if (requiresAuth && !isLoggedIn()) {
    next('/login')
  } else if (to.path === '/login' && isLoggedIn()) {
    next('/')
  } else {
    next()
  }
})

export default router
