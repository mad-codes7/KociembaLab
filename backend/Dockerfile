FROM python:3.12-slim AS build
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends build-essential cmake && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip wheel --wheel-dir /wheels -r requirements.txt
RUN pip install pybind11==2.13.6
COPY native/ /native/
RUN cmake -S /native -B /native-build -DCMAKE_BUILD_TYPE=Release -Dpybind11_DIR="$(python -m pybind11 --cmakedir)" -DCMAKE_LIBRARY_OUTPUT_DIRECTORY=/native-out && cmake --build /native-build --parallel 2 && ctest --test-dir /native-build --output-on-failure
FROM python:3.12-slim
WORKDIR /app
COPY --from=build /wheels /wheels
COPY --from=build /native-out/ /app/
COPY requirements.txt .
RUN pip install --no-index --find-links=/wheels -r requirements.txt && rm -rf /wheels
COPY . .
CMD ["uvicorn","main:app","--host","0.0.0.0","--port","8000"]
