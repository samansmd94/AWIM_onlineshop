# Green Jewelry

The owner accepted the Phase 1 implementation, documentation, local technical verification, and Git ignore hardening. The initial Git commit is the only remaining step before formal Phase 1 closure. Phase 2 awaits explicit approval. See [progress](docs/progress.md) for verification status and [AGENTS.md](AGENTS.md) for development rules.

## Local setup

The owner verified Python 3.14.7, Django 5.2.19 LTS, uv 0.13.9, Node.js 24.22.3, npm 11.19.1, Tailwind CSS 4.3.5, and PostgreSQL 17.12 through Docker Compose. The npm lockfile pins Fontsource Variable Vazirmatn 5.3.0.

1. Open Docker Desktop and run `docker info` in your own terminal. If the socket is denied in a managed session, run Docker commands in your normal terminal with the Desktop context.
2. Run `git init` from the project directory if Git metadata is absent.
3. Copy `.env.example` to `.env`. Set a local PostgreSQL password and Django secret. Generate the Django secret after the Python environment is installed using the command below.
4. Install from the supplied lockfiles. Generate the Django secret locally and put it in `.env` before running the Django commands.

```sh
uv sync --locked
uv run --locked python -c 'import secrets; print(secrets.token_urlsafe(64))'
npm ci
npm run build
docker compose up -d --wait db
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked python manage.py migrate
uv run --locked python manage.py createsuperuser
uv run --locked python manage.py runserver
```

Enter `09123456789` or another domestic Iranian mobile number when creating a local superuser. Account forms accept domestic, `+98`, and `0098` formats with ASCII, Persian, or Arabic digits and ordinary spaces. The stored identifier always uses `09xxxxxxxxx`, with 11 ASCII digits. On an existing installation, `manage.py migrate` converts legacy staff numbers and preserves their passwords and permissions. The local Compose database binds to loopback. Keep the existing volume intact when restarting.

## Verification

Run the checks from the actual repository root. See [the development workflow](AGENTS.md) for phase approval and reporting rules. pytest-django creates a PostgreSQL test database. Use a separately named fresh development database if first-migration verification is needed.

```sh
uv lock --check --offline
uv run --locked ruff check .
uv run --locked ruff format --check .
npm run build
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
docker compose config --quiet
docker compose ps
uv run --locked python manage.py shell -c 'from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("SELECT 1")
    print(cursor.fetchone())'
uv run --locked python manage.py showmigrations --plan
uv run --locked pytest -q
```

If the managed session blocks local PostgreSQL or Docker, use the normal local terminal for the affected checks. The command `uv run --locked pytest -q -m 'not django_db'` runs the database-independent subset.

The Git ignore rules cover local environment files and variants, backups and dumps in the designated local directories or under the covered root-level names, root-level patch and diff exports, and generated assets. Approved secret-free templates such as `.env.example` and `.env.<environment>.example` remain eligible for tracking.

Open [the local homepage](http://127.0.0.1:8000/) on narrow and wide viewports. Check RTL, keyboard focus, the skip link, and loading of the compiled stylesheet and local Vazirmatn font. Visit [local admin](http://127.0.0.1:8000/admin/), sign in with the staff phone and password, and verify the admin branding (مدیریت پنل ادمین), dashboard heading (داشبورد مدیریت), and the کاربران link under حساب‌های کاربری. OTP belongs to Phase 2.

Production settings read secrets from the process environment. Proxy, CSP, HSTS, production media, and hosting decisions are deployment work.
