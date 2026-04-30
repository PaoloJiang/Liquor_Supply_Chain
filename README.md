# 酒类商品销售与供应链管理系统

(Liquor Supply Chain Management System)

面向中小型酒类零售企业的仓储-分销-零售一体化管理系统。

## 系统架构

```mermaid
flowchart TB
    subgraph Client["前端 Frontend"]
        UI["Vue 3 + Element Plus"]
        Router["Vue Router"]
        Store["Pinia Store"]
        I18n["Vue I18n"]
        Charts["ECharts"]
    end

    subgraph Server["后端 Backend Flask"]
        API["REST API"]
        Auth["JWT Auth"]
        ML["ML Service"]
        Cache["Redis Cache"]
    end

    subgraph Database["数据层 Data"]
        Mongo[(MongoDB)]
        RedisCache[(Redis)]
    end

    Client --> |HTTP/JSON| API
    API --> |Query/Cache| Mongo
    API --> |Cache| RedisCache
    Auth --> |Token| Client

    style Client fill:#e1f5fe
    style Server fill:#f3e5f5
    style Database fill:#e8f5e8
```

## 功能模块

- **用户管理** - 用户角色权限管理 (admin/staff)
- **商品管理** - 酒类商品信息 CRUD
- **供应商管理** - 供应商信息维护
- **客户管理** - 会员等级与积分系统
- **库存管理** - 入库/出库/调拨/批量操作
- **销售管理** - 零售记录与销售分析
- **仓库管理** - 多仓库支持
- **智能预测** - ML 销量预测与安全库存计算
- **数据导入导出** - CSV/Excel 批量数据处理
- **活动日志** - 操作审计追踪

## 技术栈

### 前端

- Vue 3 + Vite
- Element Plus
- Pinia (状态管理)
- Vue Router
- ECharts (数据可视化)

### 后端

- Python Flask
- MongoDB (数据库)
- Redis (缓存)
- scikit-learn (机器学习)
- JWT (认证)

## 快速开始

### 环境要求

- Node.js 18+
- Python 3.10+
- MongoDB 5.0+
- Redis 6.0+ (可选)

### 后端启动

```bash
cd server

# 安装依赖
pip install -r requirements.txt

# 复制环境变量配置
cp .env.example .env

# 启动服务
python run.py
```

### 前端启动

```bash
cd client

# 安装依赖
npm install

# 开发模式
npm run dev

# 生产构建
npm run build
```

### Docker 部署

```bash
cd docker
docker-compose up -d
```

## 项目结构

```
├── client/                 # 前端 Vue 3 应用
│   ├── src/
│   │   ├── api/           # API 请求模块
│   │   ├── components/     # 公共组件
│   │   │   ├── common/     # 通用组件 (ErrorBoundary, SkeletonLoader, etc.)
│   │   │   └── charts/     # 图表组件
│   │   ├── composables/    # 组合式函数
│   │   ├── locales/        # 国际化
│   │   ├── router/         # 路由配置
│   │   ├── stores/          # Pinia 状态管理
│   │   ├── utils/           # 工具函数
│   │   └── views/           # 页面视图
│   │       └── dashboard/   # Dashboard 子组件
│   └── ...
├── server/                 # 后端 Flask 应用
│   ├── app/
│   │   ├── models/         # 数据模型
│   │   ├── routes/         # API 路由
│   │   ├── services/       # 业务逻辑
│   │   ├── repositories/   # 数据访问层
│   │   ├── utils/          # 工具函数
│   │   └── validators/      # 输入验证
│   ├── tests/              # 单元测试
│   ├── scripts/            # 工具脚本
│   └── ...
├── docker/                  # Docker 配置
└── data/                   # 数据文件
```

## 数据流

```mermaid
sequenceDiagram
    participant U as 用户
    participant C as 前端 Vue
    participant A as API 网关
    participant S as 业务服务
    participant D as MongoDB
    participant R as Redis

    U->>C: 登录请求
    C->>A: POST /api/auth/login
    A->>S: 验证用户
    S->>D: 查询用户
    D-->>S: 用户数据
    S-->>A: JWT Token
    A-->>C: 返回 Token
    C->>C: 存储 Token
    C->>U: 登录成功

    U->>C: 查看 Dashboard
    C->>A: GET /api/dashboard/stats
    A->>S: 获取统计数据
    S->>R: 检查缓存
    R-->>S: Cache Hit
    S-->>A: 统计数据
    A-->>C: 返回数据
    C->>U: 显示 Dashboard
```

## API 文档

启动服务后访问: `http://localhost:5000/api/health`

### 认证接口

| 方法 | 路径 | 描述 |
|------|------|------|
| POST | /api/auth/login | 用户登录 |
| POST | /api/auth/logout | 用户登出 |
| GET | /api/auth/profile | 获取用户信息 |

### 数据接口

| 方法 | 路径 | 描述 |
|------|------|------|
| GET | /api/dashboard/* | 看板数据 |
| GET/POST | /api/products/* | 商品管理 |
| GET/POST | /api/inventory/* | 库存管理 |
| GET/POST | /api/sales/* | 销售管理 |
| GET/POST | /api/purchase/* | 采购管理 |

## 配置说明

### 后端环境变量

详见 [server/.env.example](server/.env.example)

### 前端环境变量

详见 [client/.env.example](client/.env.example)

## 安全特性

- JWT Token 认证
- 密码强度校验
- SQL/NoSQL 注入防护
- XSS 防护
- CORS 配置
- Nginx 安全 Headers

## 许可证

MIT
