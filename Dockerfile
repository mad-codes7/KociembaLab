FROM node:22-alpine AS frontend
WORKDIR /src
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ .
RUN npm run build
FROM python:3.12-slim AS wheels
WORKDIR /src
RUN apt-get update && apt-get install -y --no-install-recommends build-essential && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt .
RUN pip wheel --wheel-dir /wheels -r requirements.txt
FROM python:3.12-slim
WORKDIR /app
COPY --from=wheels /wheels /wheels
COPY backend/requirements.txt .
RUN pip install --no-index --find-links=/wheels -r requirements.txt && rm -rf /wheels
COPY backend/ .
COPY --from=frontend /src/dist /app/web
ENV KOCIEMBA_WEB_DIR=/app/web KOCIEMBA_BENCHMARK_DB=/data/history.sqlite3 PORT=8000
RUN mkdir -p /data && useradd -m appuser && chown -R appuser:appuser /data /app
USER appuser
EXPOSE 8000
CMD ["sh","-c","uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
