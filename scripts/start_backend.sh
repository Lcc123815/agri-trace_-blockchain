#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
BACKEND_ROOT="${PROJECT_ROOT}/backend"
VENV_DIR="${BACKEND_ROOT}/.venv"
PYPROJECT_FILE="${BACKEND_ROOT}/pyproject.toml"

if ! command -v uv >/dev/null 2>&1; then
  echo "未检测到 uv，请先安装 uv 后再启动。"
  exit 1
fi

if [ ! -f "${PYPROJECT_FILE}" ]; then
  echo "未找到 pyproject.toml，无法使用 uv 管理依赖。"
  exit 1
fi

if [ ! -d "${VENV_DIR}" ]; then
  echo ".venv 不存在，先执行 uv sync 初始化依赖..."
fi

cd "${BACKEND_ROOT}"
if [ -f "${BACKEND_ROOT}/uv.lock" ]; then
  uv sync --frozen
else
  uv sync
fi

exec uv run uvicorn backend.app:app --host 0.0.0.0 --port 9002
