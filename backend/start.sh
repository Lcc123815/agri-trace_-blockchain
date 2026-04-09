#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(cd "${SCRIPT_DIR}/.." && pwd)"
BACKEND_ROOT="${SCRIPT_DIR}"
PYPROJECT_FILE="${BACKEND_ROOT}/pyproject.toml"
UV_LOCK_FILE="${BACKEND_ROOT}/uv.lock"
VENV_DIR="${BACKEND_ROOT}/.venv"
LOG_DIR="${SCRIPT_DIR}/logs"
PID_FILE="${LOG_DIR}/backend.pid"
LOG_FILE="${LOG_DIR}/backend.log"
HOST="0.0.0.0"
PORT="${BACKEND_PORT:-9002}"
TEST_PORT="${BACKEND_TEST_PORT:-9002}"

ensure_uv() {
  if ! command -v uv >/dev/null 2>&1; then
    echo "未检测到 uv，请先安装 uv。"
    exit 1
  fi
  if [ ! -f "${PYPROJECT_FILE}" ]; then
    echo "未找到 pyproject.toml，无法使用 uv 管理依赖。"
    exit 1
  fi
}

ensure_deps() {
  cd "${PROJECT_ROOT}"
  if [ -f "${UV_LOCK_FILE}" ]; then
    uv sync --project "${BACKEND_ROOT}" --frozen
  else
    uv sync --project "${BACKEND_ROOT}"
  fi
}

check_port_free() {
  local port="$1"
  if command -v ss >/dev/null 2>&1; then
    ss -ltn | grep -q ":${port} " && return 1 || return 0
  elif command -v lsof >/dev/null 2>&1; then
    lsof -iTCP -sTCP:LISTEN -P -n | grep -q ":${port} " && return 1 || return 0
  else
    return 0
  fi
}


ensure_logs() {
  mkdir -p "${LOG_DIR}"
}

is_running() {
  if [ -f "${PID_FILE}" ]; then
    local pid
    pid="$(cat "${PID_FILE}")"
    if [ -n "${pid}" ] && kill -0 "${pid}" 2>/dev/null; then
      return 0
    fi
  fi
  return 1
}

start_server() {
  ensure_uv
  ensure_deps
  ensure_logs
  if is_running; then
    echo "已在运行，PID=$(cat "${PID_FILE}")"
    exit 0
  fi
  if ! check_port_free "${PORT}"; then
    echo "端口 ${PORT} 已被占用，请先释放端口或通过 BACKEND_PORT 指定端口。"
    exit 1
  fi
  cd "${PROJECT_ROOT}"
  echo "启动后端（持久运行）..."
  nohup uv run --project "${BACKEND_ROOT}" uvicorn backend.app:app --host "${HOST}" --port "${PORT}" > "${LOG_FILE}" 2>&1 &
  echo $! > "${PID_FILE}"
  echo "已启动，PID=$(cat "${PID_FILE}")，日志：${LOG_FILE}"
}

stop_server() {
  if is_running; then
    local pid
    pid="$(cat "${PID_FILE}")"
    echo "停止后端，PID=${pid}..."
    kill "${pid}"
    rm -f "${PID_FILE}"
    echo "已停止"
  else
    echo "未检测到运行中的后端"
  fi
}

test_server() {
  ensure_uv
  ensure_deps
  ensure_logs
  if ! check_port_free "${TEST_PORT}"; then
    echo "端口 ${TEST_PORT} 已被占用，请先释放端口或通过 BACKEND_TEST_PORT 指定端口。"
    exit 1
  fi
  cd "${PROJECT_ROOT}"
  echo "测试运行后端（端口 ${TEST_PORT}）..."
  echo "按 Ctrl+C 结束测试"
  if command -v curl >/dev/null 2>&1; then
    (
      for _ in 1 2 3 4 5; do
        if command -v ss >/dev/null 2>&1; then
          ss -ltn | grep -q ":${TEST_PORT} " && break
        fi
        sleep 1
      done
      if command -v ss >/dev/null 2>&1 && ss -ltn | grep -q ":${TEST_PORT} "; then
        echo "健康检查: http://127.0.0.1:${TEST_PORT}/health"
        curl -s "http://127.0.0.1:${TEST_PORT}/health" || true
        echo
      fi
    ) &
  fi
  uv run --project "${BACKEND_ROOT}" uvicorn backend.app:app --host "${HOST}" --port "${TEST_PORT}" 2>&1 | tee -a "${LOG_FILE}"
}

show_logs() {
  ensure_logs
  if [ -f "${LOG_FILE}" ]; then
    tail -n 200 "${LOG_FILE}"
  else
    echo "暂无日志文件：${LOG_FILE}"
  fi
}

usage() {
  cat <<'EOF'
用法：
  bash backend/start.sh 1|test     测试运行
  bash backend/start.sh 2|start    持久运行
  bash backend/start.sh 3|stop     停止运行
  bash backend/start.sh 4|logs     查看日志
EOF
}

case "${1:-}" in
  1|test)
    test_server
    ;;
  2|start)
    start_server
    ;;
  3|stop)
    stop_server
    ;;
  4|logs)
    show_logs
    ;;
  *)
    usage
    exit 1
    ;;
esac
