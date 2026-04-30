# Appendix A — Code Manifest

> This table identifies all source code files created or modified during the project.
> Files are organised by directory. AI-assisted modifications are noted in the Contribution column.

---

## Frontend — `client/src/`

### API Layer (`client/src/api/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `auth.js` | Authentication API calls (login, logout, current user) | Created from scratch |
| `axios.js` | Axios HTTP client with interceptors for JWT token injection | Created from scratch |
| `config.js` | System configuration API calls | Created from scratch |
| `forecasts.js` | ML forecast API calls | Created from scratch |
| `index.js` | API module barrel export | Created from scratch |
| `inventory.js` | Inventory CRUD API calls | Created from scratch |
| `ml.js` | ML model training and prediction API calls | Created from scratch |
| `newModules.js` | Additional module API calls | Created from scratch |
| `products.js` | Product CRUD API calls | Created from scratch |
| `purchase.js` | Purchase order API calls | Created from scratch |
| `sales.js` | Sales record API calls | Created from scratch |
| `transfer.js` | Warehouse transfer API calls | Created from scratch |
| `users.js` | User management API calls | Created from scratch |
| `warehouse.js` | Warehouse CRUD API calls | Created from scratch |

### Components (`client/src/components/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `charts/SalesTrendChart.vue` | ECharts sales trend visualisation component | Created from scratch |
| `common/CommonTable.vue` | Reusable table component with pagination | Created from scratch |
| `common/ConfirmDialog.vue` | Confirmation dialog component | Created from scratch |
| `common/DataTable.vue` | Data table with sorting and filtering | Created from scratch |
| `common/EmptyState.vue` | Empty state placeholder component | Created from scratch |
| `common/ErrorBoundary.vue` | Error boundary with collapse/expand | Created from scratch; AI assisted with error handling logic |
| `common/Header.vue` | Application header with user menu and language switcher | Created from scratch; AI assisted with logout confirmation i18n |
| `common/Loading.vue` | Loading spinner component | Created from scratch |
| `common/Sidebar.vue` | Navigation sidebar with role-based menu items | Created from scratch |
| `common/SkeletonLoader.vue` | Skeleton loading placeholder | Created from scratch |

### Composables (`client/src/composables/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `useDashboard.js` | Dashboard data fetching and state management composable | Created from scratch |

### Locales (`client/src/locales/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `en-US.js` | English translation strings | Created from scratch; AI assisted with translation additions |
| `index.js` | i18n configuration and language switching utilities | Created from scratch |
| `zh-CN.js` | Chinese translation strings | Created from scratch; AI assisted with missing key additions |

### Plugins (`client/src/plugins/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `chartConfigs.js` | ECharts theme and configuration | Created from scratch |
| `echarts.js` | ECharts plugin registration | Created from scratch |
| `requestCache.js` | Axios request caching utility | Created from scratch |

### Router (`client/src/router/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `index.js` | Vue Router configuration with route guards and role-based access | Created from scratch |

### Services (`client/src/services/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `dataPrefetch.js` | Global data prefetch on app startup (warehouses, user) | Created from scratch |

### Stores (`client/src/stores/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `app.js` | Application-level state (sidebar collapse, theme) | Created from scratch |
| `auth.js` | Authentication state (token, user, login/logout) | Created from scratch |

### Utils (`client/src/utils/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `auth.js` | Token and user localStorage utilities | Created from scratch |
| `format.js` | Date and number formatting utilities | Created from scratch |
| `logger.js` | Console logger utility | Created from scratch |
| `validate.js` | Form validation helpers | Created from scratch |

### Views (`client/src/views/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `Dashboard.vue` | Main dashboard with KPI cards, charts, alerts | Created from scratch |
| `Layout.vue` | Application layout shell (sidebar + header + content) | Created from scratch |
| `Login.vue` | Login page with luxury wine-themed design | Created from scratch; AI assisted with SVG illustration and CSS animations |
| `MLAdmin.vue` | ML model training and forecast administration | Created from scratch |
| `NotFound.vue` | 404 page | Created from scratch |
| `Replenishment.vue` | Smart replenishment suggestions page | Created from scratch |
| `WarehouseManagement.vue` | Warehouse CRUD management page | Created from scratch |
| `customer/CustomerManagement.vue` | Customer CRUD management page | Created from scratch; AI assisted with el-radio deprecation fix |
| `dashboard/DashboardFilters.vue` | Dashboard filter controls (warehouse, date range) | Created from scratch |
| `dashboard/DashboardKPICards.vue` | KPI summary cards component | Created from scratch |
| `dashboard/DashboardLowStock.vue` | Low stock alert component | Created from scratch |
| `dashboard/DashboardNearExpiry.vue` | Near-expiry product alert component | Created from scratch |
| `dashboard/DashboardReplenishment.vue` | Replenishment suggestion component | Created from scratch |
| `dashboard/index.js` | Dashboard component barrel export | Created from scratch |
| `inventory/InventoryBatch.vue` | Batch sales recording page | Created from scratch |
| `inventory/InventoryIn.vue` | Inbound inventory management page | Created from scratch |
| `inventory/InventoryOut.vue` | Outbound inventory management page | Created from scratch |
| `inventory/InventoryTransfer.vue` | Inter-warehouse transfer page | Created from scratch |
| `product/ProductForm.vue` | Product create/edit form dialog | Created from scratch |
| `product/ProductList.vue` | Product listing and management page | Created from scratch |
| `profile/Profile.vue` | User profile and password change page | Created from scratch |
| `purchase/PurchaseOrders.vue` | Purchase order management page | Created from scratch |
| `sales/SalesRecords.vue` | Sales record listing with filters | Created from scratch |
| `supplier/SupplierManagement.vue` | Supplier CRUD management page | Created from scratch |
| `system/ActivityLogs.vue` | Activity log viewer page | Created from scratch |
| `system/DataImportExport.vue` | CSV/Excel import and export page | Created from scratch |
| `system/SystemSettings.vue` | System configuration page | Created from scratch |
| `user/UserManagement.vue` | User CRUD management page | Created from scratch |

### Root Files

| File | Purpose | Contribution |
|------|---------|-------------|
| `App.vue` | Root Vue component | Created from scratch |
| `main.js` | Application entry point (plugins, router, i18n registration) | Created from scratch |

---

## Backend — `server/app/`

### Models (`server/app/models/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `activity_log.py` | Activity log MongoDB model | Created from scratch |
| `config.py` | System configuration model | Created from scratch |
| `customer.py` | Customer data model | Created from scratch |
| `forecast.py` | Forecast result model | Created from scratch |
| `inventory.py` | Inventory stock model | Created from scratch |
| `inventory_log.py` | Inventory transaction log model | Created from scratch |
| `product.py` | Product data model | Created from scratch |
| `purchase_order.py` | Purchase order model | Created from scratch |
| `role.py` | Role and permission model for RBAC | Created from scratch |
| `sales_record.py` | Sales record model | Created from scratch |
| `supplier.py` | Supplier data model | Created from scratch |
| `transfer.py` | Warehouse transfer model | Created from scratch |
| `user.py` | User model with bcrypt password hashing | Created from scratch |
| `warehouse.py` | Warehouse data model | Created from scratch |

### Routes (`server/app/routes/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `__init__.py` | Blueprint registration and app factory | Created from scratch |
| `activity_logs.py` | Activity log API endpoints | Created from scratch; AI assisted with unused import cleanup |
| `auth.py` | Authentication endpoints (login, register, current user) | Created from scratch; AI assisted with unused import cleanup |
| `config.py` | System configuration endpoints | Created from scratch |
| `customers.py` | Customer CRUD endpoints | Created from scratch; AI assisted with unused import cleanup |
| `dashboard.py` | Dashboard data aggregation endpoints | Created from scratch; AI assisted with unused import cleanup |
| `data.py` | Data import/export endpoints | Created from scratch; AI assisted with filename sanitisation |
| `forecasts.py` | ML forecast endpoints | Created from scratch |
| `inventory.py` | Inventory management endpoints | Created from scratch; AI assisted with unused import cleanup |
| `ml.py` | ML model training endpoints | Created from scratch |
| `products.py` | Product CRUD endpoints | Created from scratch; AI assisted with unused import cleanup |
| `purchase.py` | Purchase order endpoints | Created from scratch |
| `sales.py` | Sales record endpoints | Created from scratch; AI assisted with unused import cleanup |
| `suppliers.py` | Supplier CRUD endpoints | Created from scratch; AI assisted with unused import cleanup |
| `transfer.py` | Warehouse transfer endpoints | Created from scratch |
| `users.py` | User management endpoints | Created from scratch; AI assisted with unused import cleanup |
| `warehouse.py` | Warehouse CRUD endpoints | Created from scratch; AI assisted with unused import cleanup |

### Services (`server/app/services/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `auth_service.py` | Authentication business logic (JWT generation, password verification) | Created from scratch |
| `baseline_service.py` | Baseline calculation service | Created from scratch |
| `config_service.py` | System configuration service | Created from scratch |
| `data_service.py` | CSV import/export service | Created from scratch |
| `export_service.py` | Excel/CSV export service | Created from scratch |
| `inventory_service.py` | Inventory business logic | Created from scratch |
| `ml_service.py` | ML model training, forecasting, and ensemble prediction | Created from scratch; AI assisted with get_sales_data fix and training optimisation |
| `model_evaluation_service.py` | Model evaluation metrics service | Created from scratch |
| `purchase_order_service.py` | Purchase order business logic | Created from scratch |
| `replenishment_service.py` | Replenishment suggestion engine | Created from scratch |
| `transfer_service.py` | Warehouse transfer business logic | Created from scratch |
| `trend_service.py` | Sales trend analysis service | Created from scratch |

### Utils (`server/app/utils/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `api_response.py` | Standardised API response envelope (success, error, paginated) | Created from scratch |
| `cache.py` | Caching utility | Created from scratch |
| `date_utils.py` | Date parsing and formatting utilities | Created from scratch |
| `decorators.py` | Authentication and authorisation decorators (token_required, admin_required) | Created from scratch |
| `error_handler.py` | Global error handler registration | Created from scratch |
| `jwt_blacklist.py` | JWT token blacklist for logout | Created from scratch |
| `jwt_utils.py` | JWT token creation and validation utilities | Created from scratch |
| `logger.py` | Application logger configuration | Created from scratch |
| `logging_config.py` | Logging configuration | Created from scratch |
| `monitoring.py` | Application monitoring utilities | Created from scratch |
| `pagination.py` | Pagination helper utilities | Created from scratch |
| `password.py` | Password hashing utilities | Created from scratch |
| `query_optimizer.py` | MongoDB query optimisation utilities | Created from scratch |
| `rate_limiter.py` | API rate limiting utility | Created from scratch |
| `rbac.py` | Role-based access control utilities | Created from scratch |
| `redis_cache.py` | Redis caching layer | Created from scratch |
| `user_validators.py` | User input validation utilities | Created from scratch |
| `validators.py` | General input validation and serialisation utilities | Created from scratch; AI assisted with bare except fix and InvalidId import |

### Validators (`server/app/validators/`)

| File | Purpose | Contribution |
|------|---------|-------------|
| `input_validator.py` | Input validation rules | Created from scratch |

### Root Files

| File | Purpose | Contribution |
|------|---------|-------------|
| `config.py` | Flask application configuration (MONGO_URI, JWT settings) | Created from scratch |
| `config_validator.py` | Configuration validation on startup | Created from scratch |

---

## Backend — `server/tests/`

| File | Purpose | Contribution |
|------|---------|-------------|
| `conftest.py` | Pytest fixtures (test client, test database) | Created from scratch |
| `test_api_response.py` | Unit tests for APIResponse utility (30 tests) | Created from scratch |
| `test_date_utils_complete.py` | Unit tests for date utilities | Created from scratch |
| `test_inventory_service.py` | Unit tests for inventory service (22 tests) | Created from scratch |
| `test_ml_integration.py` | Integration tests for ML forecast pipeline | Created from scratch |
| `test_ml_service.py` | Unit tests for ML service (12 tests) | Created from scratch |
| `test_replenishment_service.py` | Unit tests for replenishment service (18 tests) | Created from scratch |
| `test_routes.py` | Integration tests for API routes | Created from scratch |
| `test_security_utils.py` | Unit tests for JWT and password utilities (28 tests) | Created from scratch |
| `test_services.py` | Unit tests for business services | Created from scratch |
| `test_transfer_service.py` | Unit tests for transfer service (15 tests) | Created from scratch |
| `test_utils.py` | Unit tests for utility functions | Created from scratch |

---

## Scripts — `server/scripts/`

| File | Purpose | Contribution |
|------|---------|-------------|
| `import_warehouse_sales.py` | CSV data import script (307,645 rows) | Created from scratch |
| `train_ml.py` | ML training script with Flask context | Created from scratch |
| `train_ml_simple.py` | Standalone ML training script (no Flask dependency) | Created from scratch; AI assisted with feature engineering pipeline |

---

## Docker — `docker/`

| File | Purpose | Contribution |
|------|---------|-------------|
| `docker-compose.yml` | Multi-service orchestration (MongoDB, Redis, Flask, Nginx) | Created from scratch |
| `Dockerfile.client` | Frontend build and Nginx serving | Created from scratch |
| `Dockerfile.server` | Flask application container | Created from scratch |
| `start.ps1` | PowerShell startup script | Created from scratch |
| `stop.ps1` | PowerShell stop script | Created from scratch |
| `restart.ps1` | PowerShell restart script | Created from scratch |
| `logs.ps1` | PowerShell log viewing script | Created from scratch |

---

## Root Configuration Files

| File | Purpose | Contribution |
|------|---------|-------------|
| `client/package.json` | Frontend dependencies and scripts | Created from scratch |
| `client/vite.config.js` | Vite build configuration with API proxy | Created from scratch |
| `client/index.html` | HTML entry point with Google Fonts | Created from scratch; AI assisted with font loading |
| `server/requirements.txt` | Python dependencies | Created from scratch |
| `server/pytest.ini` | Pytest configuration | Created from scratch |
| `.gitignore` | Git ignore rules | Created from scratch |

---

## Summary Statistics

| Category | File Count | Lines of Code |
|----------|-----------|---------------|
| Frontend (Vue + JS) | 60 | ~13,900 |
| Backend (Python) | 60 | ~16,000 |
| Tests | 12 | ~2,500 |
| Docker/Config | 15 | ~300 |
| **Total** | **147** | **~32,700** |

---

## AI Acknowledgment

Claude (Anthropic's AI assistant) was used during development for the following purposes:

1. **Code generation**: Assisted with generating boilerplate code for Vue components, Flask routes, and utility functions
2. **Bug fixing**: Identified and fixed issues including Element Plus deprecated API usage (`el-radio` label → value), missing i18n keys, and Python bare except clauses
3. **Code review**: Scanned the codebase for deprecated APIs, unused imports, security vulnerabilities, and missing error handling
4. **ML pipeline**: Assisted with debugging the `get_db()` context issue, date filter bug, and training optimisation for the ML service
5. **Report writing**: Assisted with drafting the AT4 Project Review Report sections

All AI-generated code was reviewed, understood, and integrated by the student. The student maintains full ownership and understanding of the codebase.
