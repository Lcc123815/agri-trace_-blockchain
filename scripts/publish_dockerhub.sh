#!/usr/bin/env bash
set -euo pipefail

PROJECT_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
ENV_FILE="${PROJECT_ROOT}/.env"

if [ -f "${ENV_FILE}" ]; then
  set -a
  # shellcheck disable=SC1091
  source "${ENV_FILE}"
  set +a
fi

IMAGE="${DOCKERHUB_IMAGE:-}"
if [ -z "${IMAGE}" ]; then
  NAMESPACE="${DOCKERHUB_NAMESPACE:-}"
  REPOSITORY="${DOCKERHUB_REPOSITORY:-prompt-traceability-system}"
  TAG="${DOCKERHUB_TAG:-latest}"

  if [ -z "${NAMESPACE}" ]; then
    echo "请先在 .env 中配置 DOCKERHUB_IMAGE 或 DOCKERHUB_NAMESPACE。"
    exit 1
  fi

  IMAGE="${NAMESPACE}/${REPOSITORY}:${TAG}"
fi

cd "${PROJECT_ROOT}"

echo "[1/3] 构建前端静态资源"
bash scripts/deploy_static.sh

echo "[2/3] 构建镜像 ${IMAGE}"
docker build -f backend/Dockerfile -t "${IMAGE}" .

echo "[3/3] 推送镜像到 Docker Hub"
docker push "${IMAGE}"

echo "已完成: ${IMAGE}"
