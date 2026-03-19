#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${PROJECT_ROOT}/.venv"

if [ ! -d "${VENV_DIR}" ]; then
  echo ".venv 不存在，请先执行 bash scripts/deploy_static.sh"
  exit 1
fi

source "${VENV_DIR}/bin/activate"
cd "${PROJECT_ROOT}"
exec uvicorn backend.app:app --host 0.0.0.0 --port 9002
