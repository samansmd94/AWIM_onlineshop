FROM node:24-bookworm-slim AS frontend
WORKDIR /build
COPY package.json package-lock.json ./
RUN npm ci
COPY assets assets
COPY scripts/copy-fonts.mjs scripts/copy-fonts.mjs
COPY templates templates
COPY apps apps
COPY static static
RUN npm run build

FROM python:3.14-slim AS app
COPY --from=ghcr.io/astral-sh/uv:0.9.30 /uv /usr/local/bin/uv
WORKDIR /app
COPY pyproject.toml uv.lock ./
RUN uv sync --locked --no-dev --no-install-project
COPY deploy/requirements-gunicorn.txt /tmp/requirements-gunicorn.txt
RUN uv pip install --python /app/.venv/bin/python --require-hashes --only-binary :all: -r /tmp/requirements-gunicorn.txt
COPY apps apps
COPY config config
COPY locale locale
COPY templates templates
COPY manage.py manage.py
COPY static static
COPY deploy/gunicorn.conf.py deploy/gunicorn.conf.py
COPY --from=frontend /build/static/generated static/generated
RUN groupadd -g 10001 gj && useradd -u 10001 -g gj -M gj && \
    mkdir -p /run/gj /app/media /app/staticfiles && chown -R gj:gj /run/gj /app/media /app/staticfiles
USER 10001:10001
ENV PATH="/app/.venv/bin:$PATH" DJANGO_SETTINGS_MODULE=config.settings.production PYTHONUNBUFFERED=1
CMD ["gunicorn", "-c", "deploy/gunicorn.conf.py", "config.wsgi:application"]
