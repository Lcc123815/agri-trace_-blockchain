#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${PROJECT_ROOT}/.env"
EXAMPLE_ENV="${PROJECT_ROOT}/.env.example"

if [ ! -f "${ENV_FILE}" ]; then
  cp "${EXAMPLE_ENV}" "${ENV_FILE}"
  echo "已自动生成 .env，请按需修改其中的 MySQL 与 Docker Hub 配置。"
fi

set -a
# shellcheck disable=SC1091
source "${ENV_FILE}"
set +a

MYSQL_MODE="${MYSQL_MODE:-internal}"
MYSQL_HOST="${MYSQL_HOST:-mysql}"
MYSQL_PORT="${MYSQL_PORT:-3306}"
MYSQL_DATABASE="${MYSQL_DATABASE:-prompt_trace}"
MYSQL_USER="${MYSQL_USER:-trace}"
MYSQL_PASSWORD="${MYSQL_PASSWORD:-trace123456}"

if [ "${MYSQL_MODE}" = "external" ]; then
  export DATABASE_URL="mysql+pymysql://${MYSQL_USER}:${MYSQL_PASSWORD}@${MYSQL_HOST}:${MYSQL_PORT}/${MYSQL_DATABASE}?charset=utf8mb4"
  export MIGRATION_DATABASE_URL="${DATABASE_URL}"
else
  export DATABASE_URL="${DATABASE_URL:-mysql+pymysql://${MYSQL_USER}:${MYSQL_PASSWORD}@mysql:3306/${MYSQL_DATABASE}?charset=utf8mb4}"
  export MIGRATION_DATABASE_URL="${MIGRATION_DATABASE_URL:-mysql+pymysql://${MYSQL_USER}:${MYSQL_PASSWORD}@127.0.0.1:${MYSQL_PORT}/${MYSQL_DATABASE}?charset=utf8mb4}"
fi

cd "${PROJECT_ROOT}"

echo "[1/4] 构建前端静态资源"
bash scripts/deploy_static.sh

if [ "${MYSQL_MODE}" = "external" ]; then
  echo "[2/4] 使用外部 MySQL，启动后端容器"
  DATABASE_URL="${DATABASE_URL}" docker compose up -d --build backend
else
  echo "[2/4] 使用内置 MySQL，启动 MySQL 与后端容器"
  DATABASE_URL="${DATABASE_URL}" docker compose up -d mysql
  DATABASE_URL="${DATABASE_URL}" docker compose up -d --build backend
fi

if [ -f "${PROJECT_ROOT}/backend/data/traceability.db" ]; then
  echo "[3/4] 迁移当前 SQLite 数据到 MySQL"
  if ! bash scripts/migrate_to_mysql.sh; then
    echo "数据库迁移失败，请执行 bash scripts/migrate_to_mysql.sh 查看详细错误。"
  fi
else
  echo "[3/4] 未发现 SQLite 数据文件，跳过迁移"
fi

echo "[4/4] 部署完成"
echo "管理端: http://127.0.0.1:${BACKEND_PORT:-9003}/admin"
echo "工作人员端: http://127.0.0.1:${BACKEND_PORT:-9003}/work"
echo "消费者 H5: http://127.0.0.1:${BACKEND_PORT:-9003}/trace?code=商品编号"
