FROM node:22-alpine AS frontend
WORKDIR /src
COPY frontend/package*.json ./
RUN npm install
COPY frontend/ .
RUN npm run build
FROM python:3.12-slim AS wheels
WORKDIR /src
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt .
RUN pip wheel --wheel-dir /wheels -r requirements.txt
RUN pip install pybind11==2.13.6
COPY backend/native/ /native/
RUN cmake -S /native -B /native-build -DCMAKE_BUILD_TYPE=Release -Dpybind11_DIR="$(python -m pybind11 --cmakedir)" -DCMAKE_LIBRARY_OUTPUT_DIRECTORY=/native-out && cmake --build /native-build --parallel 2 && ctest --test-dir /native-build --output-on-failure
FROM python:3.12-slim
WORKDIR /app
COPY --from=wheels /wheels /wheels
COPY --from=wheels /native-out/ /app/
COPY backend/requirements.txt .
RUN pip install --no-index --find-links=/wheels -r requirements.txt && rm -rf /wheels
COPY backend/ .
COPY --from=frontend /src/dist /app/web
ENV KOCIEMBA_WEB_DIR=/app/web KOCIEMBA_BENCHMARK_DB=/data/history.sqlite3 PORT=8000
RUN mkdir -p /data && useradd -m appuser && chown -R appuser:appuser /data /app
USER appuser
EXPOSE 8000
CMD ["sh","-c","uvicorn main:app --host 0.0.0.0 --port ${PORT:-8000} --workers 1"]
