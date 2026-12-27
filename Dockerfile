# syntax=docker/dockerfile:1

# Stage 1: build the web page (Vite + TypeScript).
FROM node:22-slim AS web-build
WORKDIR /app/web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
# Vite writes the key into the page at build time. Render passes env vars as build args.
ARG VITE_TENSORPASS_SITE_KEY=""
ENV VITE_TENSORPASS_SITE_KEY=$VITE_TENSORPASS_SITE_KEY
RUN npm run build

# Stage 2: runtime: Python 3.12, Tesseract for OCR, the server project,
# the synthetic forms and the built web page.
FROM python:3.12-slim
# Tesseract: pytesseract calls the tesseract binary; the -ocr packages
# provide the English trained data.
RUN apt-get update && apt-get install -y --no-install-recommends tesseract-ocr tesseract-ocr-eng \
    && rm -rf /var/lib/apt/lists/*
# uv: used to create the environment from server/pyproject.toml + uv.lock.
COPY --from=ghcr.io/astral-sh/uv:latest /uv /uvx /bin/
WORKDIR /app/server
COPY server/pyproject.toml server/uv.lock ./
COPY server/formdesk ./formdesk
COPY server/forms ./forms
# The project source is present now, so uv sync installs the real formdesk package.
RUN uv sync
# The app looks for web/dist two levels above the formdesk package
# (server/formdesk/app.py -> <root>/web/dist), so put the build there.
COPY --from=web-build /app/web/dist /app/web/dist
ENV PYTHONPATH=/app/server
ENV PATH="/app/server/.venv/bin:${PATH}"
EXPOSE 8000
# Render sets PORT for web services (default 10000). Bind to it, with 8000 as
# the local default. Shell form is needed to expand ${PORT}.
CMD ["/bin/sh", "-c", "exec /app/server/.venv/bin/uvicorn formdesk.app:create_app --factory --host 0.0.0.0 --port ${PORT:-8000}"]
