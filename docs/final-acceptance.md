# Green Jewelry — final local MVP acceptance (Phase 9, Step 112)

**Date:** 2026-12-11. **Scope:** approved local MVP, not commercial launch.
The owner accepted Stage 3, including the isolated production rehearsal, and
authorized Stage 4 documentation and checkpoint preparation. All implementation
and required local acceptance evidence are complete. The final Git checkpoint
remains owner-controlled; no commit, tag, push, deployment or new phase is
authorized by this document.

## 1. Project and implemented scope

Green Jewelry (گرین جولری) is a Persian RTL single-vendor fashion jewelry shop
for Iran. The approved MVP includes responsive product discovery, categories,
normalized search, filters, offers, pagination, simple and variable SKUs, dynamic
attributes, product/variant photography and administration, guest and customer
carts, favorites and saved items, mobile OTP, profiles and addresses, checkout,
shipping quotes, inventory reservations, order history, simulated payments,
fulfillment, purchase-verified reviews, moderation and informational/error pages.
Demo catalog content is development-only; real commercial content is outstanding.
The storefront uses Persian digits, Jalali display dates, Tehran timezone and
integer Toman internally. The Persian Django admin uses password authentication;
customer and staff sessions and privileges remain isolated.

| Phase | Accepted local MVP result |
|---|---|
| 0 | Architecture and requirements approval |
| 1 | Django/PostgreSQL foundation, custom user, RTL and Persian admin |
| 2 | OTP, profiles, geography and address management |
| 3 | Catalog, pricing, stock, images, SKU administration and demonstration catalog |
| 4 | Approved storefront design, discovery, gallery and navigation |
| 5 | Guest/customer cart, wishlist, saved items and notifications |
| 6 | Shipping, checkout, reservations, orders and fulfillment foundations |
| 7 | Secure simulated payments, verification, reconciliation and fulfillment; real provider deferred |
| 8 | Verified-purchase review lifecycle, ratings, moderation, customer history |
| 9 | Security, quality, accessibility, performance, SEO and deployment preparation; owner acceptance complete, checkpoint pending |

Earlier phase records retain historical counts and interim states; this document
is the current acceptance summary.

## 2. Approved rules and architecture

- Domestic Iranian mobile identifiers are unique 11 ASCII digits (09 followed by
  nine digits); normalize supported input forms. OTP defaults to five digits,
  120 seconds expiry and 60 seconds cooldown, with cumulative mobile/network
  limits and one-time atomic consumption. Console delivery development-only.
- Browse/cart without login; require OTP and missing profile/delivery details at
  checkout, reuse saved data, merge guest cart. City shipping rules override
  province rules, discounted merchandise subtotal controls free shipping; missing
  rules block checkout.
- SKU owns integer Toman price and physical stock; active discounts respect
  validity windows and exact rounding, availability subtracts active reservations;
  default reservation duration 20 minutes. Draft/archived items not publicly sold;
  published unavailable items may be visible. Transactional checkout and payment
  protect snapshots, stock and financial history, including recovery/reconciliation.
- Verified payment, matching amount/currency/order and consumed inventory
  reservation establish review eligibility immediately at pending, confirmed,
  processing, shipped or delivered fulfillment states. Cancelled/expired/refunded,
  uncertain and unfinalized purchases do not qualify. Mock and sandbox evidence
  permitted only in development/testing under the shared policy; production rejects
  simulated evidence. One customer/product review, required 1–5 rating, optional
  title/body, moderation before publication, approved revision preserved during
  pending edit, withdrawal removes rating, original evidence immutable and alternate
  valid purchase audited. Loss of final qualifying purchase durably invalidates
  publication; fresh moderation required for restoration. Public identity abbreviated,
  historical variation and payment date used where applicable. Admin replies do not
  count toward rating. Images for reviews and helpful votes deferred.
- Modular Django SSR monolith: accounts, catalog, cart, wishlist, shipping,
  orders, payments and reviews; service-layer transactions; PostgreSQL owns
  durable records, sessions and integrity constraints. HTMX and vanilla JavaScript
  provide optional enhancements with standard forms/links as fallback.
- Python 3.14, Django 5.2.20 LTS (>=5.2.20,<5.3), Pillow 13.0.0
  (>=13.0.0,<14), PostgreSQL 17, psycopg, uv locked install; Tailwind CSS v4,
  HTMX, self-hosted Vazirmatn, npm lockfile; pytest/pytest-django, Ruff,
  Playwright and JavaScript tests. Gunicorn 27.0.1 and Nginx over private Unix
  socket; Docker Compose local rehearsal, separate persistent volumes.
  No Redis/Celery, SPA framework or public deployment.

## 3. Final verification evidence

| Evidence | Actual result | Attribution |
|---|---|---|
| Full isolated PostgreSQL backend (Step 111B) | 384/384, 23.51s | Managed |
| Concurrency selection | 41 overlapping cases passed | Managed |
| Additional explicit fresh migration probe | Passed; combined selection 42 in 4.85s | Managed |
| Pillow compatibility | 10/10, included in 384 | Managed |
| Controlled Chrome browser regression | 52/52, 83.91s | Owner-local |
| JavaScript tests | 2/2 | Managed |
| Manual acceptance | 23/23 | Owner-reported |
| Ruff, Tailwind, Django checks, migration consistency, lock consistency, Git whitespace | Passed | Managed |
| Python runtime, Gunicorn, npm vulnerability audits | No known findings reported | Owner-local |

Unique automated regression total: **438 = 384 + 52 + 2**. Focused,
concurrency, Pillow, performance and migration probes are not added to that
total. Stage 1/2 and earlier Stage 3 results are historical. No regression
was repeated in Step 112 since only documentation changed.

Owner-reported manual checks cover the eight widths 320, 375, 390, 768,
1024, 1280, 1440 and 1920 pixels; keyboard navigation/visible focus, native
selects, dependent province/city selection, keyboard checkout, screen-reader
labels/errors/updates, automatic asynchronous review filter, rapid selection
and pagination, gallery/variation interaction and repeated HTMX gallery
replacement, no-JavaScript shopping/checkout/review filtering, reduced motion,
text resize/reflow and dialog focus restoration. No formal WCAG certification;
Firefox/WebKit and wider device/assistive-technology matrix not verified.

## 4. Security, database and performance

Owner upgraded Django and Pillow; previous Pillow 12.3.0 audit reported 42
findings, updated runtime audit reported none. Gunicorn deployment and npm
audits reported no known findings. Managed version/lock and Pillow compatibility
checks passed; no unrelated dependency upgrades. Hash-pinned deployment wheels
were verified against published metadata earlier and installed in owner rehearsal.
Audit scope is runtime Python, separate Gunicorn requirements and npm dependencies;
not a comprehensive application or infrastructure security certification.
Private/session-specific responses no-store; HTMX variation, CSRF, safe redirects,
permission checks, upload validation, immutable evidence and shared payment policy
retained. Production payment/SMS/indexing fail closed.

Fresh managed and rehearsal schemas: 42 applied migrations, 46 public tables;
no new Phase 9 migrations or pending model changes. Isolated tests cover
transaction/race protection, alternate purchases and trigger parity. Original
development DB/media not modified by Step 112; no new fingerprint comparison.

Stage 2 measured 100/1,000/5,000 simple products, listing medians
19.7/21.7/35.7 ms, category 19.7/26.2/64.7 ms, search 20.2/23.8/41.5 ms,
home 27.0/32.4/29.0 ms, detail 27.1/27.9/27.8 ms. Bounded listing cards (20)
and fixed query counts across samples. Step 111B extended benchmark: 200 variable
products, 600 variants, 200 discounts, 100 reservations, 101 approved synthetic
reviews, 201 orders, warm-up then three samples per endpoint.

| Endpoint | Median ms | Queries |
|---|---:|---:|
| Rated available listing | 33.94 | 14 |
| Page 10 | 29.53 | 14 |
| Detail | 37.26 | 29 |
| Cart | 11.38 | 16 |
| Checkout review | 11.32 | 21 |
| Order history | 5.25 | 7 |
| Review history | 14.42 | 11 |
| Admin orders | 24.64 | 5 |

Eight guest requests across four threads median 83.69 ms, all HTTP 200.
EXPLAIN ANALYZE planning 1.374 ms, execution 14.052 ms, 20 rows, quicksort
76KB, reservation index scans. See stage reports for ranges and methodology.
Local synthetic metrics are not production capacity, field CWV or SLA evidence.

SEO: Persian metadata, explicit validated HTTPS origin, canonical public paths,
Open Graph, sitemap and robots; private, filtered, draft/archived URLs excluded
as appropriate, noindex by default. Product offers use actual stock and prices
(convert Toman to IRR exactly once), approved aggregate ratings only, safe JSON
serialization. No domain or public indexing authorized.

## 5. Owner-local isolated production rehearsal (accepted at Step 112)

Project `gj-stage3-1796977521`, database `gj_stage3`; separate volumes,
loopback HTTP 8080/HTTPS 8443, not the original development database or media.
All following outcomes are owner-reported, not independently executed by the
managed session.

- Docker Engine 29.8.0; four required base images downloaded; 41/41 build
  steps, both images built in approximately 38.9s. Locked Python install,
  npm ci/frontend build and hash-pinned Gunicorn installation succeeded.
- Initially zero public tables, all 42 migrations applied, 46 final tables,
  154 static files collected. PostgreSQL, Gunicorn and Nginx started; Nginx
  configuration check passed. App UID/GID 10001, socket mode 770; Nginx
  master UID 0, observed workers UID/GID 101 and supplementary GID 10001.
  Only Nginx published loopback ports; app and database unpublished.
- TLS certificate validation without disabling verification; HTTP redirect
  308, HTTPS home 200, spoofed forwarded protocol did not cause loop,
  invalid Host 421, missing Host 400. Static CSS 200 with correct MIME/cache
  headers; synthetic WebP served and persisted after app/Nginx restart.
- Private no-store, indexing disabled, expected security headers, DEBUG False,
  secure session/CSRF settings; actual admin cookie Secure, HttpOnly,
  SameSite=Lax, Path=/admin/; CSRF_USE_SESSIONS True; tokenless POST 403.
- PAYMENT_MODE disabled, PAYMENT_ALLOW_MOCK False, ZARINPAL_NETWORK_ENABLED
  False, OTP_CONSOLE_SMS False, PUBLIC_INDEXING_ENABLED False; no merchant
  or callback configured.
- Readiness 200 before isolated DB outage, 503 sanitized unavailable during
  outage, liveness 200, readiness 200 after recovery without app restart;
  schema remained 42 migrations/46 tables, original PostgreSQL healthy.
- All three rehearsal containers stopped with exit code 0, four volumes
  preserved, original development PostgreSQL healthy; HEAD unchanged.
  Docker Hub temporary HTTP 403 resolved owner-locally, cause unknown, no
  configuration change needed. Missing ps handled via /proc without adding
  packages. Managed Docker and browser restrictions were resolved by
  owner-local evidence, not by claiming managed runtime execution.

This demonstrates isolated restart persistence and outage recovery, not a
complete production backup restoration rehearsal. HSTS remains zero;
the expected Django deployment warning security.W004 is intentional.

## 6. Development, deployment and operations

Ordinary development on existing installation: start Docker Desktop and
existing DB if needed, `uv sync --locked`, `npm ci` and `npm run build` when
dependencies/assets need rebuilding, then `uv run python manage.py runserver`
on port 8000. Keep local .env and media private; retain the original DB volume.
New installations only: configure local secrets, migrate and create staff user
as documented in README. No additional original migration required by Phase 9.
Production preparation/rehearsal procedure: [deployment runbook](deployment-runbook.md).
CI verification workflow prepared; no GitHub-hosted run or publication authorized.

Recommend scheduled OTP cleanup, expired reservation reconciliation, operator
inspection of uncertain payments, readiness/5xx/latency/connection/disk
monitoring, restricted sanitized logs, and alerting for backup or inventory
failures. Coordinate pg_dump custom-format backups with protected media
snapshots, record app revision/migration state/checksums, encrypt and store
off-host, restore only into a fresh isolated database/media location, check
archive integrity, row/invariant counts and media samples before acceptance.
Suggested retention 7 daily/4 weekly/6 monthly, RPO 24h/RTO 4h provisional,
not measured. No jobs activated by this step.

## 7. Deferred requirements and commercial gates

Local MVP acceptance does not authorize public commercial operation:
- Provision real hosting, approved domain/DNS and trusted certificates plus
  renewal; pin immutable base-image digests, configure production firewall
  and least-privilege access; enable HSTS only after real-domain HTTPS
  validation (no preload or subdomains without decision).
- Verify genuine Zarinpal sandbox transactions, provider minimum amount and
  ambiguous verification responses before separately authorized commercial
  activation. Integrate approved external SMS provider and verify delivery.
- Verify real Iranian geography/shipping rates and shipping/returns policies,
  actual catalog imagery/content and legal, privacy and commercial policies.
- Operational monitoring, alerts, scheduling, encrypted off-host backups,
  full production restoration rehearsal and measured recovery objectives.
- Actual GitHub Actions execution after authorized publication, production
  field performance/CWV, wider browser/device testing and accessibility review.
- Activate public indexing only with explicit authorization.
- Deferred optional features include review images/helpful voting, custom
  admin dashboard and minor favicon branding polish. No release-blocking
  favicon defect reported. Redis/Celery not justified for current scope.

## 8. Release and repository status

At Step 112 start: branch main, HEAD a0c627d (Implement verified-purchase
reviews and ratings through Phase 8), 26 modified tracked + 22 new candidates,
zero staged. Stage 4 adds this document and updates existing documentation only.
Final expected 49 candidates: 26 modified tracked and 23 untracked, zero
deletions, zero staged, no new migrations. No existing source changes discarded.
Recommended owner commit: Complete Phase 9 quality assurance and production
deployment preparation. Owner must review exact inventory, stage explicitly,
check staged whitespace/diff and commit locally; no tag/push/publication
or commercial launch authorization. Phase 9 local MVP is accepted; final Git
checkpoint is outstanding.
