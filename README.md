# 农产品区块链溯源系统 V2.0

基于二维码链式传递的农产品全链路溯源系统

## 🌟 系统特点

- ✅ **链式溯源流程**：管理员 → 农户 → 运输 → 工厂 → 商店 → 消费者
- ✅ **扫码操作**：每个环节扫码填写信息，自动上链，生成下一环节二维码
- ✅ **区块链存证**：每个环节数据上链，不可篡改
- ✅ **分层架构**：前端按角色分文件夹，结构清晰
- ✅ **界面美观**：使用 Element Plus，操作简单直观

## 📁 项目结构

```
├── backend/                    # 后端
│   ├── models.py              # 数据模型
│   ├── main.py                # 主应用
│   ├── routers/               # 路由
│   │   ├── auth.py           # 认证
│   │   ├── product_admin.py  # 管理员商品管理
│   │   └── trace.py          # 溯源链（扫码和提交）
│   ├── qrcode_service.py     # 二维码生成
│   ├── logger_service.py     # 日志服务
│   └── file_service.py       # 文件上传
├── frontend/admin/            # Web 管理端（仅管理员）
│   └── src/
│       ├── pages/
│       │   └── admin/        # 管理员页面
│       └── router/           # 路由配置
├── frontend/uniapp/           # uniapp 移动端（农户/运输/工厂/商店/消费者）
├── main.py                    # 启动文件
├── start.sh                   # 启动脚本
└── init_db.py                # 数据库初始化
```

## 🚀 快速开始

### 一键部署（推荐）

现在默认支持“后端直接托管三套前端静态资源”：

- `/admin`：管理端
- `/work`：工作人员端
- `/`：消费者 H5

首次部署直接执行：

```bash
bash scripts/deploy_static.sh
bash scripts/start_backend.sh
```

后端 Python 依赖现在由 `uv` 统一管理；如果你需要手动初始化依赖，先执行：

```bash
cd backend && uv sync
```

当前项目建议使用 `Python 3.12`。

启动后统一从 `http://127.0.0.1:8000` 访问：

- 管理端：`http://127.0.0.1:8000/admin`
- 工作人员端：`http://127.0.0.1:8000/work`
- 消费者 H5：`http://127.0.0.1:8000/trace?code=商品编号`

### 1. 初始化数据库

```bash
cd backend && uv run python -m backend.init_db
```

### 2. 启动后端

**方式一：直接运行**
```bash
cd backend && uv run python -m backend.main
```

**方式二：使用脚本**
```bash
bash backend/start.sh 2
```

后端将在 http://127.0.0.1:8000 启动。

如果你已经执行过 `bash scripts/deploy_static.sh`，那前端页面也会一起由后端托管：

- 管理端：`/admin`
- 工作人员端：`/work`
- H5：`/`

### 3. 单独启动 Web 管理端（开发模式）

```bash
cd frontend/admin
npm install  # 首次运行需要安装依赖
npm run dev
```

前端将在 http://localhost:3003 启动，只允许管理员账号登录。

### 4. 单独启动 uniapp 移动端（开发模式）

```bash
cd frontend/uniapp
npm install
npm run dev:h5
```

默认业务角色入口会跑在 http://localhost:3001 。

如果你要把消费者溯源页单独放到另一个 H5 端口，再启动：

```bash
cd frontend/uniapp
npm run dev:h5:trace
```

这样消费者溯源入口会跑在 http://localhost:3002 。

后续也可以直接编译到微信小程序或 App。

### 5. 二维码落地页配置

后端不再写死 `yourdomain.com`。当前默认建议统一挂到同一个后端域名下面：

默认环境变量建议这样配：

```bash
export MOBILE_APP_BASE_URL="http://127.0.0.1:8000/work/#"
export CONSUMER_TRACE_BASE_URL="http://127.0.0.1:8000/trace"
```

这样会自动生成：
- 扫码填写页：`/work/#/pages/submit/index`
- 入驻申请页：`/pages/onboarding/index`

消费者溯源页默认走根路径 H5 的 `/trace?code=商品编号`。

如果你确实要单独覆盖某一页，再额外配置：

```bash
export MOBILE_SCAN_BASE_URL="http://127.0.0.1:8000/work/#/pages/submit/index"
export CONSUMER_TRACE_BASE_URL="http://127.0.0.1:8000/trace"
export MOBILE_ONBOARDING_BASE_URL="http://127.0.0.1:8000/work/#/pages/onboarding/index"
```

## 👥 测试账号

| 角色 | 用户名 | 密码 | 功能 |
|------|--------|------|------|
| 管理员 | admin | 123123 | 创建商品模板，生成农户二维码 |
| 农户 | farmer01 | 123123 | 扫码填写种植信息，生成运输二维码 |
| 运输方 | logistics01 | 123123 | 扫码填写运输信息，生成工厂二维码 |
| 工厂 | factory01 | 123123 | 扫码填写加工信息，生成商店二维码 |
| 商店 | store01 | 123123 | 扫码填写入库信息，生成消费者溯源码 |

## 📋 使用流程

### 1. 管理员创建商品
1. 登录管理员账号
2. 进入"商品管理"
3. 点击"创建商品"
4. 填写商品信息，上传图片
5. 创建成功后显示农户扫码二维码
6. 下载或打印二维码给农户

### 2. 农户填写种植信息
1. 登录农户账号
2. 进入"扫码填写"
3. 输入或扫描商品编号
4. 填写种植地点、日期、方式
5. 可选上传现场照片
6. 提交后自动上链
7. 显示运输方二维码，发送给运输方

### 3. 运输方填写物流信息
1. 登录运输方账号
2. 扫描农户提供的二维码
3. 填写车辆、司机、时间等信息
4. 提交后自动上链
5. 生成工厂二维码

### 4. 工厂填写加工信息
1. 登录工厂账号
2. 扫描运输方提供的二维码
3. 填写加工工艺、质检报告
4. 提交后自动上链
5. 生成商店二维码

### 5. 商店填写入库信息
1. 登录商店账号
2. 扫描工厂提供的二维码
3. 填写入库时间、货架位置、价格
4. 提交后自动上链
5. 生成消费者溯源码（最终二维码）

### 6. 消费者查看溯源信息
1. 扫描商品上的最终二维码
2. 查看完整溯源链
3. 验证区块链数据

## 🔧 技术栈

### 后端
- FastAPI - Web 框架
- SQLAlchemy - ORM
- SQLite - 数据库
- Pydantic - 数据验证
- python-jose - JWT 认证
- qrcode - 二维码生成

### 前端
- Vue 3 - 前端框架
- TypeScript - 类型支持
- Element Plus - UI 组件库
- Vue Router - 路由管理
- Axios - HTTP 客户端
- Tailwind CSS - 样式框架

## 📊 数据模型

### Product（商
---

## 6. 消费者溯源查看

消费者最终扫描的是商店提交后生成的二维码，默认会跳到：

```text
http://127.0.0.1:5174/#/pages/trace/index?product_code=商品编号
```

如果你仍想保留原来的 `frontend/h5` 页面，可以继续单独维护；但当前主链路已经改为以 `frontend/uniapp` 为默认移动端入口。

## 7. 核心接口说明（当前版本）

### 7.1 认证接口

- `POST /api/auth/token`
  - 表单字段：`username`, `password`, `grant_type=password`
  - 返回 JWT token
- `GET /api/auth/me`
  - 获取当前登录用户和角色

### 7.2 管理员接口

- `POST /api/admin/products/create`
  - 创建商品模板，并生成农户扫码二维码
- `GET /api/admin/products/list`
  - 查看商品列表
- `GET /api/admin/products/{product_code}`
  - 查看商品完整溯源链
- `POST /api/admin/products/{product_code}/assign`
  - 下发给指定农户

### 7.3 业务角色接口

- `GET /api/trace/scan/{product_code}`
  - 扫码后读取商品和上游链路信息
- `POST /api/trace/farmer/submit`
  - 农户提交种植信息并生成运输二维码
- `POST /api/trace/logistics/submit`
  - 运输方提交物流信息并生成工厂二维码
- `POST /api/trace/factory/submit`
  - 工厂提交加工信息并生成商店二维码
- `POST /api/trace/store/submit`
  - 商店提交入库信息并生成消费者二维码

## 8. 注意事项

- 当前使用 SQLite，正式环境建议迁移 MySQL 或 PostgreSQL。
- 区块链部分目前是项目内模拟链式存证，适合演示和课程设计；如果要上真实联盟链，需要替换为链节点 SDK 接入。
- `frontend/uniapp` 这次已完成工程骨架和主链路页面，但你本地首次运行前仍需先执行 `npm install`。
