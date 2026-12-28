FROM node:22-bookworm-slim AS web
WORKDIR /build
COPY package*.json verify-next.cjs ./
RUN npm ci --no-audit --no-fund
COPY app ./app
COPY public ./public
COPY next.config.mjs workspace.js ./
ENV NEXT_TELEMETRY_DISABLED=1 TRACELEARN_EXPORT=1
RUN npm run build

FROM python:3.13-slim-bookworm
WORKDIR /srv
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng && rm -rf /var/lib/apt/lists/*
COPY requirements.txt .
RUN pip install --no-cache-dir -r requirements.txt
COPY backend ./backend
COPY --from=web /build/out ./out
ENV TRACELEARN_HOSTED=1 PYTHONDONTWRITEBYTECODE=1
USER 10001
CMD ["sh","-c","exec python -m uvicorn backend.main:app --host 0.0.0.0 --port ${PORT:-10000}"]
