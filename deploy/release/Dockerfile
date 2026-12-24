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
FROM python:3.14-slim
WORKDIR /app
COPY --from=app /app/ /app/
RUN apt-get -o APT::Update::Error-Mode=any update && DEBIAN_FRONTEND=noninteractive apt-get install -y --only-upgrade login.defs passwd && rm -rf /var/lib/apt/lists/*
RUN mkdir -p /run/gj media staticfiles && chown 10001:10001 /run/gj media staticfiles
USER 10001:10001
ENV PATH="/app/.venv/bin:$PATH" DJANGO_SETTINGS_MODULE=config.settings.production PYTHONUNBUFFERED=1 PYTHONDONTWRITEBYTECODE=1
CMD ["gunicorn", "-c", "deploy/gunicorn.conf.py", "config.wsgi:application"]
