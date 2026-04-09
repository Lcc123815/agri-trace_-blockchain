FROM python:3.12-slim

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    TZ=Asia/Shanghai \
    UV_LINK_MODE=copy \
    UV_INDEX_URL=https://pypi.org/simple \
    PATH="/app/backend/.venv/bin:$PATH"

WORKDIR /app

RUN apt-get update \
    && apt-get install -y --no-install-recommends curl ca-certificates \
    && rm -rf /var/lib/apt/lists/*

COPY --from=ghcr.io/astral-sh/uv:0.6.14 /uv /uvx /bin/

COPY backend/pyproject.toml backend/uv.lock /app/backend/
RUN sed -i 's#https://pypi.tuna.tsinghua.edu.cn#https://pypi.org#g' /app/backend/pyproject.toml /app/backend/uv.lock \
    && uv sync --project /app/backend --no-dev

COPY backend /app/backend

RUN mkdir -p /app/backend/data /app/backend/uploads /app/backend/qrcodes /app/backend/logs

EXPOSE 9002

CMD ["uvicorn", "backend.app:app", "--host", "0.0.0.0", "--port", "9002"]
