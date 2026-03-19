#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${PROJECT_ROOT}/.venv"
STATIC_ROOT="${PROJECT_ROOT}/backend/static"
REQ_FILE="${PROJECT_ROOT}/requirements.txt"
if [ ! -f "${REQ_FILE}" ]; then
  REQ_FILE="${PROJECT_ROOT}/backend/requirements.txt"
fi

install_node_deps() {
  set +e
  npm ci  
  local install_status=$?
  set -e

  if [ "${install_status}" -eq 0 ]; then
    return
  fi

  echo "npm ci 失败，改用 npm install（不修改 package-lock）"
  npm install --package-lock=false --legacy-peer-deps
}

echo "[1/4] 准备 Python 环境"
if [ ! -d "${VENV_DIR}" ]; then
  python3 -m venv "${VENV_DIR}"
fi
source "${VENV_DIR}/bin/activate"
python -m pip install --upgrade pip
if [ -f "${REQ_FILE}" ]; then
  python -m pip install -r "${REQ_FILE}"
else
  echo "未找到 requirements.txt，请确认路径或手动安装依赖。"
  exit 1
fi

echo "[2/4] 构建管理端 -> /admin"
pushd "${PROJECT_ROOT}/frontend/admin" >/dev/null
install_node_deps
VITE_API_BASE_URL="" VITE_PUBLIC_BASE="/admin/" npm run build
popd >/dev/null
rm -rf "${STATIC_ROOT}/admin"
mkdir -p "${STATIC_ROOT}/admin"
cp -R "${PROJECT_ROOT}/frontend/admin/dist/." "${STATIC_ROOT}/admin/"

echo "[3/4] 构建工作人员端 -> /work"
pushd "${PROJECT_ROOT}/frontend/worker" >/dev/null
install_node_deps
VITE_API_BASE_URL="" VITE_PUBLIC_BASE="/work/" npm run build:h5
popd >/dev/null
rm -rf "${STATIC_ROOT}/work"
mkdir -p "${STATIC_ROOT}/work"
cp -R "${PROJECT_ROOT}/frontend/worker/dist/build/h5/." "${STATIC_ROOT}/work/"

# 兼容 uni-app tabBar 静态资源
if [ -d "${PROJECT_ROOT}/frontend/worker/static" ]; then
  mkdir -p "${STATIC_ROOT}/work/static"
  cp -R "${PROJECT_ROOT}/frontend/worker/static/." "${STATIC_ROOT}/work/static/"
fi

echo "[4/4] 构建 H5 -> /"
pushd "${PROJECT_ROOT}/frontend/h5" >/dev/null
install_node_deps
VITE_API_BASE_URL="" VITE_PUBLIC_BASE="/" npm run build
popd >/dev/null
rm -rf "${STATIC_ROOT}/h5"
mkdir -p "${STATIC_ROOT}/h5"
cp -R "${PROJECT_ROOT}/frontend/h5/dist/." "${STATIC_ROOT}/h5/"

mkdir -p "${PROJECT_ROOT}/backend/uploads" "${PROJECT_ROOT}/backend/qrcodes"

cat <<'EOF'

静态资源已经构建完成。
启动命令：
source .venv/bin/activate && uvicorn backend.app:app --host 0.0.0.0 --port 9002

访问路径：
- 管理端: /admin
- 工作人员端: /work
- H5: /
EOF
