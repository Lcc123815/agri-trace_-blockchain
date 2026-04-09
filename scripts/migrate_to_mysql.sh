#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_ROOT="${PROJECT_ROOT}/backend"

if [ -f "${PROJECT_ROOT}/.env" ]; then
  set -a
  # shellcheck disable=SC1091
  source "${PROJECT_ROOT}/.env"
  set +a
fi

MYSQL_MODE="${MYSQL_MODE:-internal}"

if [ -z "${MIGRATION_DATABASE_URL:-}" ]; then
  if [ "${MYSQL_MODE}" = "external" ]; then
    export MIGRATION_DATABASE_URL="mysql+pymysql://${MYSQL_USER:-trace}:${MYSQL_PASSWORD:-trace123456}@${MYSQL_HOST:-127.0.0.1}:${MYSQL_PORT:-3306}/${MYSQL_DATABASE:-prompt_trace}?charset=utf8mb4"
  else
    export MIGRATION_DATABASE_URL="mysql+pymysql://${MYSQL_USER:-trace}:${MYSQL_PASSWORD:-trace123456}@127.0.0.1:${MYSQL_PORT:-3306}/${MYSQL_DATABASE:-prompt_trace}?charset=utf8mb4"
  fi
fi

cd "${PROJECT_ROOT}"
uv sync --project "${BACKEND_ROOT}"
exec uv run --project "${BACKEND_ROOT}" python -m backend.migrate_sqlite_to_mysql
