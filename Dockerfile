# syntax=docker/dockerfile:1

# Stage 1: build the web page (Vite + TypeScript).
FROM node:22-slim AS web-build
WORKDIR /app/web
COPY web/package.json web/package-lock.json ./
RUN npm ci
COPY web/ ./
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
RUN uv sync
COPY server/formdesk ./formdesk
COPY server/forms ./forms
# The app looks for web/dist two levels above the formdesk package
# (server/formdesk/app.py -> <root>/web/dist), so put the build there.
COPY --from=web-build /app/web/dist /app/web/dist
ENV PYTHONPATH=/app/server
ENV PATH="/app/server/.venv/bin:${PATH}"
EXPOSE 8000
CMD ["/app/server/.venv/bin/uvicorn", "formdesk.app:create_app", "--factory", "--host", "0.0.0.0", "--port", "8000"]
