# 农产品区块链溯源系统 V2.0

基于二维码链式流转的农产品全链路溯源系统。

## 系统概览

- 链路流程：管理员 → 农户 → 物流 → 工厂 → 商店 → 消费者
- 核心能力：扫码填报、环节流转、链式存证、溯源展示
- 部署形态：FastAPI 后端统一托管三套前端静态资源
  - `/admin`：管理端
  - `/work`：工作人员端
  - `/`：消费者 H5
- 数据库：MySQL 8

## 项目结构

```text
.
├── backend/                 # FastAPI 后端
│   ├── app.py               # 应用入口
│   ├── models.py            # SQLAlchemy 模型与数据库连接
│   ├── routers/             # 业务路由
│   ├── services/            # 业务服务
│   ├── static/              # 前端构建产物（由脚本生成）
│   └── Dockerfile
├── frontend/
│   ├── admin/               # Vue 3 管理端
│   ├── worker/              # uni-app/H5 工作人员端
│   └── h5/                  # 消费者 H5
├── scripts/
│   ├── deploy_static.sh     # 构建三套前端并拷贝到 backend/static
│   ├── deploy_one.sh        # 一键部署：构建 + 启动 + 数据迁移
│   ├── migrate_to_mysql.sh  # SQLite -> MySQL 迁移
│   ├── publish_dockerhub.sh # 打包并推送 Docker Hub
│   └── start_backend.sh     # 本地启动后端
├── docker-compose.yml       # Docker Compose 部署
└── .env.example             # Docker / MySQL 环境变量示例
```

## 技术栈

### 后端

- FastAPI
- SQLAlchemy
- MySQL 8
- Pydantic
- python-jose
- qrcode

### 前端

- Vue 3
- TypeScript
- Element Plus
- uni-app
- Tailwind CSS

## 默认测试账号

| 角色 | 用户名 | 密码 |
| --- | --- | --- |
| 超级管理员 | `admin` | `123123` |
| 农户 | `farmer01` | `123123` |
| 物流 | `logistics01` | `123123` |
| 工厂 | `factory01` | `123123` |
| 商店 | `store01` | `123123` |

## 环境要求

- Python `3.12`
- Node.js `18+`
- `uv`
- MySQL `8.0+`（本地开发）
- Docker / Docker Compose（Docker 部署）

---

## 方式一：Docker Compose 一键部署

这是当前推荐方式，支持两种数据库模式：

- `MYSQL_MODE=internal`：使用项目内置 MySQL
- `MYSQL_MODE=external`：使用你自己的 MySQL

### 0）直接拉取镜像并启动

如果你不想本地构建，也可以直接拉取已经发布好的镜像：

```bash
docker pull yyy887/prompt-traceability-system:11
docker pull mysql:8.4
```

如果你希望直接用 `docker run` 启动，下面是一组最小可用命令：

```bash
docker network create prompt-trace-net

docker run -d \
  --name prompt-trace-mysql \
  --network prompt-trace-net \
  -e TZ=Asia/Shanghai \
  -e MYSQL_ROOT_PASSWORD=123456 \
  -e MYSQL_DATABASE=prompt_trace \
  -e MYSQL_USER=trace \
  -e MYSQL_PASSWORD=trace123456 \
  -p 3306:3306 \
  -v "$(pwd)/docker/mysql:/var/lib/mysql" \
  mysql:8.4 \
  --character-set-server=utf8mb4 \
  --collation-server=utf8mb4_unicode_ci

docker run -d \
  --name prompt-trace-backend \
  --network prompt-trace-net \
  -e TZ=Asia/Shanghai \
  -e PYTHONPATH=/app \
  -e DATABASE_URL='mysql+pymysql://trace:trace123456@prompt-trace-mysql:3306/prompt_trace?charset=utf8mb4' \
  -e MOBILE_APP_BASE_URL='http://127.0.0.1:9003/work/#' \
  -e MOBILE_SCAN_BASE_URL='http://127.0.0.1:9003/work/#/pages/submit/index' \
  -e MOBILE_ONBOARDING_BASE_URL='http://127.0.0.1:9003/work/#/pages/onboarding/index' \
  -e CONSUMER_TRACE_BASE_URL='http://127.0.0.1:9003/trace' \
  -p 9003:9002 \
  -v "$(pwd)/backend/data:/app/backend/data" \
  -v "$(pwd)/backend/uploads:/app/backend/uploads" \
  -v "$(pwd)/backend/qrcodes:/app/backend/qrcodes" \
  -v "$(pwd)/backend/logs:/app/backend/logs" \
  yyy887/prompt-traceability-system:11
```

启动后访问：

- 管理端：`http://127.0.0.1:9003/admin`
- 工作人员端：`http://127.0.0.1:9003/work`
- 消费者 H5：`http://127.0.0.1:9003/trace?code=商品编号`

### 1）一条命令直接部署

```bash
bash scripts/deploy_one.sh
```

这个命令会自动完成：

- 生成 `.env`
- 构建三套前端静态资源
- 启动后端容器
- 按模式决定是否启动内置 MySQL
- 将 `backend/data/traceability.db` 迁移到 MySQL

### 2）选择数据库模式

#### 方案 A：使用项目内置 MySQL

```bash
MYSQL_MODE=internal bash scripts/deploy_one.sh
```

#### 方案 B：使用你自己的 MySQL

```bash
MYSQL_MODE=external \
MYSQL_HOST=127.0.0.1 \
MYSQL_PORT=3306 \
MYSQL_DATABASE=prompt_trace \
MYSQL_USER=trace \
MYSQL_PASSWORD=trace123456 \
bash scripts/deploy_one.sh
```

### 3）按需修改环境变量

```bash
cp .env.example .env
```

如果你需要自定义端口、数据库密码、Docker Hub 镜像名或二维码访问地址，再编辑 `.env` 后重新执行：

```bash
bash scripts/deploy_one.sh
```

如果你希望直接在一条 `docker` 命令里传入 MySQL 账号密码，也可以这样：

```bash
MYSQL_MODE=external \
MYSQL_ROOT_PASSWORD=123456 \
MYSQL_DATABASE=prompt_trace \
MYSQL_USER=trace \
MYSQL_PASSWORD=trace123456 \
MYSQL_HOST=127.0.0.1 \
DATABASE_URL='mysql+pymysql://trace:trace123456@127.0.0.1:3306/prompt_trace?charset=utf8mb4' \
docker compose up -d --build backend
```

### 4）访问地址

- 管理端：`http://127.0.0.1:9003/admin`
- 工作人员端：`http://127.0.0.1:9003/work`
- 消费者 H5：`http://127.0.0.1:9003/trace?code=商品编号`
- 健康检查：`http://127.0.0.1:9003/health`

### 5）常用命令

```bash
# 查看日志
docker compose logs -f backend
docker compose logs -f mysql

# 停止服务
docker compose down

# 停止并删除数据库数据
docker compose down -v
```

> MySQL 数据默认持久化在 `docker/mysql/`。

### 5）单独执行数据库迁移

---

## 方式二：本地开发运行

### 1）准备 MySQL 数据库

先在本地创建数据库，例如：

```sql
CREATE DATABASE prompt_trace
  CHARACTER SET utf8mb4
  COLLATE utf8mb4_unicode_ci;
```

然后设置连接串：

```bash
export DATABASE_URL="mysql+pymysql://trace:trace123456@127.0.0.1:3306/prompt_trace?charset=utf8mb4"
```

### 2）安装后端依赖

```bash
cd backend
uv sync
```

### 3）初始化数据库

```bash
cd backend
uv run python -m backend.init_db
```

### 4）构建三套前端静态资源

```bash
bash scripts/deploy_static.sh
```

### 5）启动后端

```bash
bash scripts/start_backend.sh
```

启动后默认访问：

- 管理端：`http://127.0.0.1:9002/admin`
- 工作人员端：`http://127.0.0.1:9002/work`
- 消费者 H5：`http://127.0.0.1:9002/trace?code=商品编号`

---

## 数据库说明

### 当前策略

- 正式部署默认使用 MySQL
- 本地若未提供 `DATABASE_URL`，代码仍保留 SQLite 回退，便于快速调试
- 连接驱动已切换为 `PyMySQL`

### Docker 默认连接串

```text
mysql+pymysql://trace:trace123456@mysql:3306/prompt_trace?charset=utf8mb4
```

### 关键环境变量

| 变量名 | 说明 |
| --- | --- |
| `MYSQL_MODE` | `internal` 或 `external` |
| `MYSQL_HOST` | 容器内 MySQL 主机名，默认 `mysql` |
| `DATABASE_URL` | 数据库连接串 |
| `MIGRATION_DATABASE_URL` | 本机执行迁移脚本时连接 MySQL 的地址 |
| `BACKEND_PORT` | 宿主机映射端口，默认 `9003` |
| `MYSQL_PORT` | 宿主机 MySQL 端口，默认 `3306` |
| `MYSQL_DATABASE` | 数据库名 |
| `MYSQL_USER` | 数据库用户 |
| `MYSQL_PASSWORD` | 数据库密码 |
| `MYSQL_ROOT_PASSWORD` | MySQL root 密码 |
| `DOCKERHUB_IMAGE` | 完整镜像名，如 `yourname/prompt-traceability-system:latest` |
| `DOCKERHUB_NAMESPACE` | Docker Hub 命名空间 |
| `DOCKERHUB_REPOSITORY` | Docker Hub 仓库名 |
| `DOCKERHUB_TAG` | Docker Hub 标签 |
| `MOBILE_APP_BASE_URL` | 工作人员端基础地址 |
| `MOBILE_SCAN_BASE_URL` | 扫码填报页地址 |
| `MOBILE_ONBOARDING_BASE_URL` | 入驻申请页地址 |
| `CONSUMER_TRACE_BASE_URL` | 消费者溯源页地址 |

## Docker Hub 发布

先在 `.env` 里配置：

```bash
DOCKERHUB_IMAGE=yourname/prompt-traceability-system:latest
```

然后执行：

```bash
bash scripts/publish_dockerhub.sh
```

这个脚本会自动：

- 构建前端静态资源
- 打包后端镜像
- 推送到 Docker Hub

## 业务流程

### 1. 管理员创建商品

1. 登录管理端
2. 创建商品模板
3. 系统生成农户扫码二维码

### 2. 农户填写种植信息

1. 扫码进入填报页
2. 提交种植地点、时间、图片等信息
3. 系统生成物流二维码

### 3. 物流填写运输信息

1. 扫描上游二维码
2. 填写司机、车辆、运输时间等信息
3. 系统生成工厂二维码

### 4. 工厂填写加工信息

1. 扫描物流二维码
2. 填写工艺、质检、批次信息
3. 系统生成商店二维码

### 5. 商店填写入库信息

1. 扫描工厂二维码
2. 填写入库、上架、价格信息
3. 系统生成最终消费者溯源码

### 6. 消费者查看溯源

扫描最终二维码后，可查看完整链路、环节信息与链上记录。

## 常用接口

### 认证

- `POST /api/auth/token`
- `GET /api/auth/me`

### 管理端

- `POST /api/admin/products/create`
- `GET /api/admin/products/list`
- `GET /api/admin/products/{product_code}`
- `POST /api/admin/products/{product_code}/assign`

### 溯源链路

- `GET /api/trace/scan/{product_code}`
- `POST /api/trace/farmer/submit`
- `POST /api/trace/logistics/submit`
- `POST /api/trace/factory/submit`
- `POST /api/trace/store/submit`

## 补充说明

- 区块链部分当前为项目内模拟链式存证，适合演示、课程设计与业务原型。
- 若要接入真实联盟链，可在现有链式记录基础上替换为链节点 SDK。
- 若前端页面更新后未生效，请重新执行 `bash scripts/deploy_static.sh` 后再重建 Docker 镜像。
