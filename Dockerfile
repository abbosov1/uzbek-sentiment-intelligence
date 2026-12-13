ARG WEB_STAGE=web_build
FROM node:22-alpine AS web_build
WORKDIR /app/frontend
ENV NEXT_TELEMETRY_DISABLED=1
COPY frontend/package*.json ./
RUN npm ci --no-audit --no-fund
COPY frontend/app/ app/
COPY frontend/components/ components/
COPY frontend/public/ public/
COPY frontend/tsconfig.json frontend/next-env.d.ts frontend/next.config.mjs ./
RUN npm run build

FROM scratch AS web_prebuilt
COPY frontend/out /app/frontend/out

FROM ${WEB_STAGE} AS frontend

FROM python:3.12-slim
ENV PYTHONDONTWRITEBYTECODE=1 PYTHONUNBUFFERED=1 STATE_DIR=/var/lib/usi OPENBLAS_NUM_THREADS=1
WORKDIR /app
RUN apt-get update && apt-get install -y --no-install-recommends git fonts-dejavu-core libgomp1 && rm -rf /var/lib/apt/lists/*
COPY backend/requirements.txt backend/requirements.txt
RUN pip install --no-cache-dir -r backend/requirements.txt
COPY backend/ backend/
COPY ml/src/ ml/src/
COPY ml/archive/ ml/archive/
COPY ml/release/ ml/release/
COPY ml/reports/ ml/reports/
COPY frontend/public/namuna.csv frontend/public/namuna.csv
COPY --from=frontend /app/frontend/out frontend/out
RUN chmod -R a+rX /app && useradd --create-home --uid 10001 usi && mkdir -p /var/lib/usi && chown -R usi:usi /var/lib/usi
USER usi
EXPOSE 8000
CMD ["uvicorn","backend.app.main:app","--host","0.0.0.0","--port","8000"]
