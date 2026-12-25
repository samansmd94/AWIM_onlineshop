# AWIMShop

[![Verify](https://github.com/samansmd94/AWIM_onlineshop/actions/workflows/verify.yml/badge.svg?branch=main)](https://github.com/samansmd94/AWIM_onlineshop/actions/workflows/verify.yml)
[![Release candidate](https://img.shields.io/badge/release-v2.0.0--rc.2-19335b)](https://github.com/samansmd94/AWIM_onlineshop/releases/tag/v2.0.0-rc.2)
![Django](https://img.shields.io/badge/Django-5.2-0c4b33)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-17-336791)

A bilingual, single-vendor storefront for Iran. Browse in Persian or English, buy a product with a simulated payment, then follow the order through the Persian operations dashboard.

![AWIMShop Persian desktop storefront with department navigation and campaign artwork](docs/screenshots/home-fa.jpg)

[Try the demo](#try-the-demo) · [Screenshots](#screenshots) · [Architecture](#architecture) · [Development](#development) · [Deployment status](#deployment-status)

## Try the demo

You need Git and Docker with Compose v2 or newer. The first build downloads images and dependencies. No host Python, Node.js, provider accounts or local environment file are needed.

~~~sh
git clone https://github.com/samansmd94/AWIM_onlineshop.git
cd AWIM_onlineshop
docker compose -f compose.demo.yml up --build
~~~

Open **[AWIMShop on port 8766](http://127.0.0.1:8766/)** when the server starts. Keep the terminal attached and private. Use synthetic data only.

1. Switch languages in the header. Try the [variable espresso machine](http://127.0.0.1:8766/product/demo-100/) or add one [discounted cookware set](http://127.0.0.1:8766/product/demo-101/) to an empty cart.
2. Check out with a synthetic 11-digit mobile number starting with `09`. Enter the one-time code printed in the Compose terminal within two minutes. No SMS is sent.
3. Enter a sample name, select Tehran (تهران) for both province and city, and use a fictitious address with a ten-digit postal code. The cookware example totals **260,000 Toman** after discount and shipping.
4. Place the order, open the test gateway and choose success. Inspect [order history](http://127.0.0.1:8766/orders/). You can also try failure or cancellation on a new order. No money changes hands.

Stop with **Ctrl+C** or run `docker compose -f compose.demo.yml stop`. Repeat the startup command to resume. The demo keeps its own database, media and generated keys.

**Explore operations** — in a second terminal, create a staff login with a different synthetic mobile and a unique password.

~~~sh
docker compose -f compose.demo.yml exec web python manage.py createsuperuser
~~~

[Administration](http://127.0.0.1:8766/admin/) · [Operations](http://127.0.0.1:8766/admin/operations/) · [Torob readiness](http://127.0.0.1:8766/admin/catalog-discovery/) · [Troubleshooting and alternative launcher](docs/awim/demo.md)

## Screenshots

Captured with Playwright against the synthetic catalog. Select an image for a closer look.

| Catalog and filters | Variant selection |
| --- | --- |
| ![English catalog with search and price filters](docs/screenshots/catalog-filters.jpg) | ![Earbuds with a selected variant](docs/screenshots/product-detail.jpg) |
| **Checkout review** | **Simulated order confirmation** |
| ![Delivery and order totals](docs/screenshots/checkout-review.jpg) | ![Successful mock purchase](docs/screenshots/simulated-confirmation.jpg) |
| **Persian operations dashboard** | **Products and inventory** |
| ![Order operations](docs/screenshots/operations.jpg) | ![Product administration](docs/screenshots/inventory.jpg) |

<p align="center">
  <img src="docs/screenshots/mobile-fa.jpg" width="32%" alt="Persian mobile storefront, right to left">
  <img src="docs/screenshots/mobile-en.jpg" width="32%" alt="English mobile storefront, left to right">
</p>

[English desktop](docs/screenshots/home-en.jpg) · [Cart](docs/screenshots/cart.jpg) · [Payment simulator](docs/screenshots/simulator.jpg)

## What the store supports

| Area | Capabilities |
| --- | --- |
| Shopping | Responsive Persian RTL and English LTR layouts, department navigation, search, filters, comparisons, wishlists and cart |
| Checkout | Mobile OTP authentication, saved addresses, shipping rates, stock reservations, order tracking and payment reconciliation |
| Catalog | Product variants, images, publication controls, discounts, price and inventory history, [CSV dry runs and import/export](docs/awim/catalog-csv.md) |
| Store operations | Fulfillment, support, return and refund review, reports, store configuration, policy revisions and SEO metadata |
| Integrations | Kavenegar SMS and Zarinpal payment adapters, duplicate-payment safeguards and local [Torob Product API v3 validation](docs/awim/torob-integration.md) |

## Architecture

Django 5.2 serves HTML from a modular monolith. Tailwind CSS 4, HTMX and JavaScript enhance server-rendered forms. PostgreSQL 17 holds commercial state. The deployment package uses Gunicorn behind Nginx.

~~~mermaid
flowchart LR
    Browser --> Store[Storefront]
    Staff --> Admin[Admin and operations]
    Store --> Django[Django services]
    Admin --> Django
    Django --> DB[(PostgreSQL)]
    Django --> Media[Media storage]
    Django --> Demo[Demo OTP and payment simulator]
    Django --> Catalog[Local Torob validation]
    Django -. pending activation .-> Providers[Kavenegar and Zarinpal]
    Torob[Hosted Torob discovery] -. pending .-> Catalog
~~~

The server checks prices and inventory, binds payment attempts to orders and guards against duplicate callbacks. Uncertain payment outcomes require reconciliation. See [architecture](docs/architecture.md), [database design](docs/database-design.md) and [engineering decisions](docs/decisions.md).

## Development

For a fresh development database, install Docker Compose, uv, Python 3.14 and Node.js 24. Use GNU gettext for translation work. This setup runs Django on the host and uses a separate PostgreSQL service on port 5432.

~~~sh
uv sync --locked
npm ci
npm run build
cp -n .env.example .env
uv run --locked python -c 'import secrets; print(secrets.token_urlsafe(64))'
~~~

Run the generator separately for `DJANGO_SECRET_KEY`, `OTP_DIGEST_SECRET` and `POSTGRES_PASSWORD`. Set the three distinct values privately in `.env` before first startup. Keep existing installation secrets unchanged.

~~~sh
docker compose up -d --wait db
uv run --locked python manage.py migrate
uv run --locked python manage.py createsuperuser
uv run --locked python manage.py runserver 127.0.0.1:8000
~~~

Open [development](http://127.0.0.1:8000/). Use the Docker demo above for a populated catalog.

## Testing and CI

The [RC2 verification run](https://github.com/samansmd94/AWIM_onlineshop/actions/runs/51619328994) passed **687 checks across three test suites** at `8b537ef` — 590 PostgreSQL tests, 92 Chromium browser tests and 5 JavaScript tests.

~~~sh
uv run --locked pytest -q tests --ignore=tests/browser
uv run --locked playwright install chromium
uv run --locked pytest -q tests/browser --browser chromium
node --test tests/*.test.cjs
~~~

[GitHub Actions](.github/workflows/verify.yml) also checks formatting, migrations, translations, frontend assets, the deployment image and dependency audits. It does not deploy the site.

## Deployment status

**Completed locally** — pre-deployment engineering, the isolated demo, local integration work and a [CI-verified release candidate](https://github.com/samansmd94/AWIM_onlineshop/releases/tag/v2.0.0-rc.2).

**Still required** — hosted infrastructure, HTTPS, monitoring, off-site backups, production security reassessment, Kavenegar delivery verification, official Zarinpal sandbox and live checks, Torob activation, real merchandise and public launch.

The demo uses Django debug mode on loopback. Keep it private. CI temporarily excludes **CVE-2026-137940** for Pillow 13.0.0 from the runtime audit. The [deployment checklist](docs/awim/deployment-checklist.md) records the residual risk and reassessment requirement. Passing CI does not establish production security clearance.

[Operations guide](docs/awim/phase-6-operational-guide.md) · [Provider verification](docs/awim/provider-verification.md) · [Production configuration](docs/awim/production-configuration.md) · [Deployment runbook](docs/deployment-runbook.md) · [Roadmap](docs/development-roadmap.md)

## License

This repository does not include a project-wide license grant. Contact the repository owner before redistributing or reusing the code or artwork.
