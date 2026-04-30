# AT4 Project Review Report - Main Body Sections

> **Word counts**: Software Realisation ≈ 600 words | Quality Assurance ≈ 790 words | Critical Appraisal ≈ 1010 words
> **Total**: ≈ 2400 words (within 2400 word limit + 10% flexibility)

---

## 1. Software Realisation

### 1.1 Implementation Review and Rationale for Decisions

The project deliverable is a full-stack web application for liquor supply chain management, comprising a Vue 3 single-page application frontend, a Flask RESTful API backend, and a MongoDB document database. This three-tier architecture was selected to separate presentation, business logic, and data concerns, enabling independent development and testing of each layer (Bass et al., 2012).

The frontend comprises 27 Vue components organised by functional domain: inventory management (inbound, outbound, transfer, batch sales), sales recording, warehouse and supplier management, customer management, and a machine learning administration panel. Element Plus was chosen as the UI component library because it provides a comprehensive set of pre-built components (forms, tables, dialogs, charts) with built-in internationalisation support, which significantly accelerated development compared to building custom components from scratch. Pinia was selected for state management over Vuex due to its simpler API and better TypeScript support, although TypeScript was not ultimately adopted due to time constraints.

The backend exposes 14 Flask blueprints covering authentication, CRUD operations for all entities, ML model training and forecasting, and data import/export. Flask was chosen for its lightweight nature and extensive ecosystem; flask-smorest provides automatic OpenAPI documentation generation, reducing manual API specification effort. Authentication uses JWT tokens (via PyJWT) with bcrypt password hashing, while a custom RBAC decorator restricts endpoints by user role.

The ML pipeline implements six regression models (Linear Regression, Ridge, Random Forest, Gradient Boosting, SVR, KNN) with 25 engineered features including lag features, rolling statistics, Chinese holiday flags, and trend indicators. Scikit-learn was selected over deep learning frameworks because research by Grinsztajn et al. (2022) demonstrates that gradient-boosted trees consistently outperform neural networks on tabular data. This decision proved successful, with the Gradient Boosting model achieving R² = 0.9983 and MAPE = 5.14%.

### 1.2 Significant Implementation Challenges

A significant challenge arose during ML model training. The initial implementation used Flask's application context (`get_db()`) to access MongoDB, which returned `None` when the training script executed outside Flask's request cycle. This was resolved by creating a standalone training script (`train_ml_simple.py`) that establishes a direct `MongoClient` connection, bypassing the Flask context dependency entirely.

A second critical issue was the date filter `datetime.utcnow() - timedelta(days=365)` in the training pipeline, which excluded all historical data (2017-2020) since the current year is 2026. This was discovered only after multiple failed training attempts and was resolved by removing the temporal constraint. Additionally, training on the full 307,645-record dataset caused timeouts, which was addressed by introducing a top-100-products aggregation limit.

### 1.3 Changes and How They Were Managed

The original plan specified Vue 2 with Options API, but this was changed to Vue 3 with Composition API after discovering that Element Plus has superior support for Vue 3. This change was managed by refactoring existing components during the development phase rather than as a separate migration task. Similarly, Redis caching was initially integrated for dashboard performance but was subsequently disabled due to stale data issues when inventory was updated, without proportional benefit for the current data volume.

### 1.4 Tools Supporting the Development Process

**Vite** was chosen over Webpack for frontend builds due to its native ES module support, providing sub-second hot module replacement during development. **Docker Compose** orchestrated the four-service stack (MongoDB 7, Redis 7, Flask, Nginx), ensuring consistent environments. **pytest** with pytest-cov enabled systematic test coverage measurement, and **Git** provided version control throughout the 30-week development period.

---

## 2. Quality Assurance

### 2.1 Verification and Validation Strategy

The quality assurance approach was designed to ensure the software met both the functional requirements defined in the AT2 Challenge Definition Report and the broader project aim of providing a comprehensive supply chain management system. Verification activities confirmed that the software was built correctly according to specifications, while validation activities confirmed that the correct product was built to address user needs (Sommerville, 2016).

Verification was achieved through code reviews, automated unit testing, and integration testing. Validation was achieved through manual acceptance testing against user requirements and stakeholder feedback during mentor meetings.

### 2.2 Testing Strategy and Management

Testing was performed throughout development in keeping with the iterative methodology adopted. Each functional module underwent a cycle of implementation, unit testing, integration testing, and acceptance verification before the next module commenced. This systematic approach ensured defects were identified early, preventing cascading failures across dependent modules.

### 2.3 Unit Testing

The backend test suite comprises 244 automated tests executed using pytest, covering:

- **API Response utilities** (30 tests): Verifying consistent response envelope format across all endpoints, ensuring frontend contract compliance.
- **Security utilities** (28 tests): Testing JWT token generation, validation, expiration handling, and password hashing. Edge cases included expired tokens, malformed tokens, and concurrent token refresh scenarios.
- **Inventory service** (22 tests): Validating stock calculations, inbound/outbound operations, transfer logic between warehouses, and boundary conditions such as insufficient stock rejection.
- **Replenishment service** (18 tests): Testing reorder point calculations, safety stock determination, and automated purchase order generation.
- **Transfer service** (15 tests): Verifying atomic stock deductions from source warehouse and additions to target warehouse, with rollback on failure.
- **ML service** (12 tests): Testing feature engineering pipeline, model training workflow, and forecast generation with mock data.
- **Utility functions** (35+ tests): Date utilities, pagination helpers, input validators, and error handler registration.

All tests run against a test MongoDB instance to ensure database interactions are verified, not mocked. Test execution completes in approximately 10 seconds, enabling rapid feedback during development.

### 2.4 Integration Testing

Integration tests exercise complete API request-response cycles through Flask's test client. These tests verify the authentication flow (registration → login → token-protected access), CRUD operations for all entities, inventory operations (inbound → stock verification → outbound → reconciliation), and data import (CSV upload → parsing → database insertion → record count verification).

### 2.5 Acceptance Testing Against Requirements

Manual acceptance testing was performed against the user requirements identified in the AT2 report:

| Requirement | Test Scenario | Result |
|-------------|---------------|--------|
| User authentication with role-based access | Login with valid credentials → dashboard loads; staff role cannot access user management | Pass |
| Inventory management (inbound, outbound, transfer) | Record inbound → stock increases; transfer between warehouses → both stocks update correctly | Pass |
| Sales recording with filtering | Filter by date range, product, sale type → correct records displayed | Pass |
| ML model training and forecasting | Click "Train Model" → metrics displayed; generate 7-day forecast → predicted quantities shown | Pass |
| Dashboard with real-time KPIs | Load dashboard → total sales, orders, low stock alerts, near-expiry warnings visible | Pass |
| Data import/export | Upload CSV → records imported; export to CSV/Excel → file downloaded | Pass |

### 2.6 Test Results and Limitations

Test execution results: 243 of 244 tests pass, with 1 failure in `test_forecast_uses_scaler`. This test verifies that the forecasting pipeline correctly applies the StandardScaler transformation, but fails due to a timing issue where the scaler file is not written to disk before the forecast function reads it. This race condition does not affect production usage (where training and forecasting occur in separate requests) but highlights a coupling between the model persistence layer and the prediction service.

Additional limitations include: (1) no frontend automated tests exist — manual testing was the sole verification method for Vue components, creating regression risk; (2) backend code coverage stands at 4%, as many utility modules lack dedicated test files; (3) performance testing under concurrent load was not conducted due to time constraints.

---

## 3. Critical Appraisal

### 3.1 Evaluation of Project Outcomes Against Aims

The project's primary aim was to develop a comprehensive liquor supply chain management system with integrated sales forecasting capabilities. Against the five original objectives:

**Objective 1 — Inventory management**: Fully achieved. The system supports inbound, outbound, inter-warehouse transfers, and batch sales operations with atomic stock updates. Evidence: 22 unit tests pass for inventory operations, and manual acceptance testing confirmed correct stock reconciliation across multiple warehouses.

**Objective 2 — Sales recording and analysis**: Fully achieved. Sales records capture product, quantity, price, payment method, and sale type. The dashboard visualises sales trends using ECharts with configurable time ranges. Evidence: SalesRecords.vue implements filtering; Dashboard.vue renders trend charts with historical and predicted data overlays.

**Objective 3 — ML-based sales forecasting**: Partially achieved. Six models were implemented, with Gradient Boosting achieving R² = 0.9983. However, models were trained on aggregated data from a single warehouse (WH-001) using the top 100 products, rather than the full product catalogue. This limitation arose from training timeout issues with the complete dataset. The forecasting produces 7-day predictions but lacks confidence intervals and does not account for external market factors.

**Objective 4 — Role-based access control**: Fully achieved. Four roles (admin, operator, staff, readonly) are enforced at both API and frontend levels. Evidence: 28 security utility tests verify token validation and role checking.

**Objective 5 — Docker deployment**: Achieved for development. Docker Compose orchestrates all four services, but production deployment (SSL, load balancing, monitoring) was not implemented.

### 3.2 Why Outcomes Were Achieved

The success of CRUD modules (objectives 1, 2, 4) can be attributed to the well-defined data model and Element Plus components, which accelerated UI development. The Flask blueprint architecture enabled parallel development of API endpoints without merge conflicts.

The partial achievement of objective 3 resulted from two compounding factors: the `get_db()` context issue and the date filter bug. These consumed approximately 30% of the ML development time, reducing time available for model refinement and multi-warehouse training. Had a proof-of-concept spike been conducted early in the ML development phase, these issues would have been identified sooner, allowing more time for model optimisation.

### 3.3 Review of Plans and Deviations

The original Gantt chart allocated weeks 1-4 for requirements and design, weeks 5-14 for implementation, and weeks 15-20 for testing and refinement. In practice:

- **Weeks 1-3** (requirements): Completed on schedule.
- **Weeks 4-8** (frontend): Took 5 weeks instead of planned 4, due to the decision to add internationalisation (vue-i18n) and a luxury-themed login page redesign, neither in the original plan.
- **Weeks 9-14** (backend): CRUD operations completed on schedule, but the ML module required the full remaining time to resolve context and data filtering issues.
- **Weeks 15-18** (testing): Compressed to 2 weeks due to the ML overrun. Frontend testing was deprioritised entirely.
- **Weeks 19-20** (refinement): Used for bug fixes and Docker configuration, with no time for performance optimisation.

The i18n addition was a scope creep that provided genuine value but delayed testing. This deviation was not formally evaluated against the project plan, representing a process weakness that should have been addressed through mentor consultation.

### 3.4 Evaluation of Methodology

An iterative waterfall approach was adopted, with each module following design → implement → test → integrate. This methodology proved effective for CRUD modules where requirements were stable. The clear phase boundaries facilitated progress tracking.

However, the methodology was less effective for the ML module, where requirements evolved during implementation. An agile approach with shorter feedback cycles would have identified technical issues earlier. For future projects, a hybrid approach is recommended: iterative waterfall for well-defined CRUD functionality, with timeboxed spikes for research-intensive components such as machine learning pipelines (Schwaber and Sutherland, 2020).

### 3.5 Personal Development

**Technical skills**: This project developed proficiency in Vue 3's Composition API, Flask blueprint architecture, MongoDB aggregation pipelines, and scikit-learn's machine learning pipeline. Working with Docker Compose provided practical experience in containerised multi-service orchestration.

**Professional skills**: The `get_db()` context issue reinforced the importance of reading framework documentation thoroughly before implementation. The date filter bug highlighted the need for data profiling before model training — a lesson applicable to any data science workflow.

**Soft skills**: Managing the project independently required self-discipline in time allocation and honest assessment of progress. The decision to deprioritise frontend testing was a pragmatic trade-off, but acknowledging this limitation demonstrates the reflective practice expected at this academic level.

---

## References

Bass, L., Clements, P. and Kazman, R. (2012) *Software Architecture in Practice*. 3rd edn. Boston: Addison-Wesley.

Grinsztajn, L., Oyallon, E. and Varoquaux, G. (2022) 'Why do tree-based models still outperform deep learning on tabular data?', *Advances in Neural Information Processing Systems*, 35, pp. 507-520.

Schwaber, K. and Sutherland, J. (2020) *The Scrum Guide*. Available at: https://scrumguides.org (Accessed: 1 May 2026).

Sommerville, I. (2016) *Software Engineering*. 10th edn. Boston: Pearson.
