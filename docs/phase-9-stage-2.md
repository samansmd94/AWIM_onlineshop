# Phase 9 Stage 2 — consolidated corrections (Step 109/109.1)

**Step 112 closure:** Stage 2 and Stage 3 accepted. Prior blocked/pending statements below are historical; owner completed 52/52 Chrome tests, 23/23 manual checks and isolated production rehearsal. See [final acceptance](final-acceptance.md) for current status and evidence.

## Baseline and scope

Accepted baseline: main, a0c627d (Phase 8). Stage 1 audit had 11 individual
findings (0 critical, 1 high, 8 medium, 2 low), grouped into 10 correction
entries because ARC-02/03 were grouped. Historical Stage 1 isolated PostgreSQL
347 passed in 21.96s; owner-local Chrome 52 passed in 81.20s, zero failures.
These are baseline results, not Stage 2 regression results.

## Corrections

- SEC-01: shared payment evidence query checks order identity, exact amount,
  IRT, verified state and timestamp, and permitted provider/environment pairs.
  Mock/test and Zarinpal/sandbox evidence is allowed only in development/testing.
  Production fails closed; external payment remains prohibited. Fulfillment
  requires paid pending order, nonempty items and consumed reservations; review
  eligibility remains independent of delivery, with five permitted fulfillment
  statuses, ownership and historical product checks. Cancelled, expired, refunded,
  uncertain and incomplete purchases remain excluded.
- DB-01: existing PostgreSQL trigger policy retained (reviews.0006); no schema
  change. Additional invalid alternative purchase cases verify durable invalidation,
  immutable evidence and rating removal against ORM behavior. Existing tests cover
  alternative valid purchases, production connection setting, moderation and all
  five fulfillment statuses. No original migration or record changes.
- SEC-03: conservative private/no-store response policy for dynamic pages,
  including session-specific navigation, HTMX fragments, checkout, payments,
  accounts and administration. Vary Cookie and HX-Request, with HX-Target on
  product detail. Static and media paths are exempt from this middleware.
- PERF-01 / ARC-01: PostgreSQL variant eligibility/price filtering, ordering
  and pagination before card hydration. Numeric intermediates preserve integer
  Toman rounding and eligible discount boundaries; existing pricing service
  renders page cards. Stable tie ordering, stock/reservations, category/search,
  selected attributes and rating filters retained. No new indexes or cache service.
- A11Y-01 / ARC-02: brand-green #4B6858 control borders in review, catalog and
  order-filter controls (approx. 6.2:1 against white versus 2.1:1 old review
  border). RTL and native controls retained; affected review templates split
  into overview and results. Owner-approved HTMX GET on select change replaces
  only review results/pagination, resets page, synchronizes requests with replace,
  shows loading status, preserves overview and gallery, provides noscript submit.
  Browser lifecycle now tests selection and unchanged URL; actual browser run
  deferred to consolidated Stage 3, not a separate acceptance gate.
- SEO-01/02: configured HTTPS public origin, opt-in production indexing,
  default noindex for development and private/filter/search/fragment responses;
  safe robots.txt and sitemap of published public routes; canonical and social
  metadata, escaped JSON-LD for store/site/product/offer/rating/breadcrumb.
  IRR price equals visible Toman times ten; unrated products omit aggregate rating.
  No invented production domain or commercial details.
- SEC-02: validated DJANGO_HSTS_SECONDS (0–63072000), default off pending
  deployment decision; secure cookies and HTTPS redirect preserved, no forwarded
  HTTPS header trust, preload or includeSubDomains activation. Production deploy
  check intentionally retains security.W004 while HSTS is zero.
- ARC-03: this record supersedes historical phase status for current work.
  Phase 9 Stage 3 remains separately authorized.

## Actual verification

Commands use uv run --locked --offline with local UV_CACHE_DIR as needed.
Initial targeted selection (storefront, reviews, payments, orders): 151 passed,
1 failed in 12.57s (13 queries vs existing limit 12). Removed unnecessary
specification prefetch; original query assertion passed alone in 0.85s.
Subsequent storefront plus new Stage 2 tests: 28 passed in 1.90s.
Additional trigger parity selection: 7 passed, 15 deselected in 0.85s.
Selections overlap; do not sum as unique regression count.
Ruff lint passed; Tailwind build passed (52ms compiler time).
Development Django check zero issues; migration consistency no changes.
Production settings subprocess checks: default HSTS/indexing off, explicit
86400/HTTPS origin/indexing accepted, negative/excessive/noninteger HSTS and
indexing without origin rejected. Secure cookies and redirect true, proxy
header unset. Production deploy check one expected W004 warning.
Browser collection 52 tests in 0.07s. Managed Chrome execution previously
blocked by SIGABRT/EPERM; not retried. Docker socket previously unavailable.
Git whitespace check passed; no staging, commits or pushes.

## Catalog performance

Isolated PostgreSQL synthetic datasets of simple products, one variant each,
10% percentage discounts. Warm-up plus three measured requests per endpoint.
Recovered complete benchmark after connection interruption: 1 passed in 43.87s.
Values below are median [min–max] milliseconds, not direct like-for-like
comparisons with Stage 1 single requests.

| Endpoint | Stage 1 100 / 1000 | Stage 2 100 | Stage 2 1000 | Stage 2 5000 | Queries | Python cards/variants |
|---|---:|---:|---:|---:|---:|---:|
| Listing | 49.3 / 144.2 | 19.7 [19.2–22.4] | 21.7 [21.5–22.0] | 35.7 [34.2–36.3] | 10 | 20/20 |
| Home | 25.3 / 55.0 | 27.0 [27.0–28.1] | 32.4 [30.8–63.3] | 29.0 [28.5–30.4] | 16 | 12/12 |
| Category | 23.5 / 107.7 | 19.7 [19.2–21.5] | 26.2 [26.0–26.5] | 64.7 [49.1–77.7] | 11 | 20/20 |
| Search | 21.3 / 155.8 | 20.2 [18.6–21.7] | 23.8 [23.8–24.0] | 41.5 [40.7–41.7] | 10 | 20/20 |
| Detail | 27.9 / 28.5 | 27.1 [26.2–27.4] | 27.9 [27.0–29.9] | 27.8 [27.4–30.9] | 19 | 4/4 related |

EXPLAIN (not ANALYZE) shows top-level limit, correlated price subplans,
variant/product and discount/product bitmap index scans, discount target index,
cover image index and recursive category visibility. Counts are fixed across
datasets; SQL work still scales with matched products, particularly category
filtering. Variable-rich, reservation-heavy, rated and high-offset datasets,
EXPLAIN ANALYZE and concurrent load remain extended Stage 3 verification.
Existing functional tests cover combined variants, stock and discount boundaries.
Previous review scaling 1/5/10/20: cards 6/6/6/6; public 7/7/7/7;
history 16/13/13/13; admin 2/2/2/2 (historical, not rerun).

## Historical remaining gates at Stage 2 (superseded by Step 112)

Stage 3: comprehensive isolated PostgreSQL and browser regression, responsive
matrix, real native-select keyboard and screen reader, no-JS and repeated gallery
replacement, broader WCAG 2.2 AA, dependency vulnerability verification,
production-like infrastructure, HSTS/trusted proxy and configured public origin
verification. Owner-local browser command:
`uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short`.
52 collected; no separate review-filter acceptance cycle.
Preserve genuine external Zarinpal sandbox verification, provider minimum-amount
uncertainty, conservative ambiguous responses, external SMS/payment disabled,
production activation prohibited and actual merchandise photos before launch.
Ordinary local start remains `uv run python manage.py runserver` on port 8000.
Original database/media not intentionally modified; no new fingerprint or
restoration comparison was performed. Stage 2 is not owner accepted; Stage 3
not started.
