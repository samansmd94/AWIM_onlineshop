# Phase 7 — payment verification and acceptance

Baseline 1930025; existing Phase 6 owner acceptance remains historical.
Mock mode and injected sandbox transport share initiation and verification
services. External transport fails closed by default; production disabled.
No external transaction was executed.

## Architecture and evidence

- payments/models.py, migrations 0001/0002: durable attempt UUID, immutable
  Toman amount, scoped authority/reference uniqueness, one unresolved or
  verified attempt per order, PostgreSQL history guard. Mock receipts are
  immutable provider evidence. tests/test_payments.py covers guard and reversal.
- payments/services.py: order lock before attempt lock, products and variants
  in ascending ID order, then reservation rows; provider calls outside
  service atomic sections. Successful verification consumes reservations
  and stock atomically. Late receipts require reconciliation, not fulfillment.
  Concurrent callback/initiation/cancel/expiry/stock tests and rollback tests
  exercise these paths. Ambiguous attempts block automatic retries.
- payments/zarinpal.py: source contract from official Python SDK revision
  f402671430246fd7e244ef29c47f14fe56f706d1, resources/Payments.py,
  Verifications.py, Inquiries.py, zarinpal_utils/Validator.py, zarinpal.py
  and tests/test_pythonSdk.py under the SDK source tree. Sandbox origin,
  v4 request/verify/inquiry, StartPay and UUID/authority format verified
  from source. Minimum amount conflict (1000 vs 10000 Rial) handled by
  conservative 10000 Rial threshold without changing amount. Code 100
  requires reference; code 101 remains unresolved absent verified evidence.
  Inquiry is transport-only, not authoritative settlement. No SDK installed.
- tests/test_zarinpal.py exercises injected transport; test_sandbox_shared_lifecycle
  exercises initiation, callback, duplicate verification and stock consumption.
  Operational sandbox transport is present but network activation is disabled by default.
- orders detail/history, payments mock/callback templates: Persian SSR;
  existing stepper completes on paid status. Admin records read-only;
  orders require verified attempt and consumed reservations for fulfillment.
  Browser cases prepared; actual Chrome verification must be recorded separately.

## Historical owner-local migration preparation (subsequently completed in Step 98)
After approval for development migration, stop writers manually and verify
database identity. Create a protected backup outside the repository:
```sh
umask 077
mkdir -p "$HOME/GreenJewelry-Verification"
backup=$(mktemp "$HOME/GreenJewelry-Verification/phase7.XXXXXX")
docker compose exec -T db sh -c 'pg_dump -Fc -U "$POSTGRES_USER" "$POSTGRES_DB"' > "$backup"
test -s "$backup" && docker compose exec -T db pg_restore -l < "$backup"
shasum -a 256 "$backup"
uv run --locked python manage.py migrate --plan
```
Check each exit status; readable catalog is not a restoration test.
After separate approval:
```sh
uv run --locked python manage.py migrate payments
uv run --locked python manage.py showmigrations payments
uv run --locked python manage.py check
PAYMENT_MODE=mock uv run --locked python manage.py runserver 127.0.0.1:8000
```
Dependencies: orders.0001_initial -> payments.0001_initial ->
payments.0002_financial_guard. Existing orders.0002 remains applied.
Do not reverse 0001 after payment data exists; restore requires separate approval.
No changes to original database/media/server were made by this implementation.
No external payment setup or credentials required for mock mode.

Browser command:
```sh
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
```

## Historical manual acceptance checklist (before owner execution)
Use fictional data and mock mode only. The original checklist below is historical; final owner-reported acceptance is recorded in Step 100.
1. Login using terminal OTP, add item and complete checkout. [ ]
2. Confirm unpaid order and reserved stock. [ ]
3. Open mock gateway; verify test-only label and no card form. [ ]
4. Simulate failure and cancellation; retry same order, no stock deduction. [ ]
5. Simulate pending result; ensure no additional attempt. [ ]
6. Simulate success; verify reference, completed stepper, history, consumed
   reservation and exactly one stock deduction. [ ]
7. Reload result and confirm no duplicate deduction. [ ]
8. Admin inspect read-only payment, filter verified queue, confirm,
   process, enter tracking, ship, deliver; verify customer history. [ ]
9. Verify late payment shows reconciliation rather than fulfillment. [ ]
10. Disable mock mode after testing. [ ]

Phase 9 physical keyboard, screen reader, manual no-JS and broader audit
deferrals remain unchanged. No Phase 8, staging, commit or deployment.

## Fresh final execution
- PostgreSQL: 275 passed in 17.16s.
- Payment and adapter selection: 28 passed in 1.97s.
- Concurrent selection: 37 passed, 238 deselected in 3.69s.
- Payment migration reversal: 1 passed, 20 deselected in 0.56s.
- Django checks and migration consistency passed; Ruff lint and format
  (128 files), uv lock check, Tailwind build and git diff --check passed.
- Browser: 47 collected; managed Chrome not rerun because of established
  execution restriction. No browser passes claimed for this revision.
- External real network transport intentionally disabled by default; no external
  transaction or live sandbox acceptance. Owner mock acceptance pending.

## Final operational transport correction

The standard library HTTPS transport in apps/payments/transport.py uses
a fixed sandbox host and exact allowlisted request/verify/inquiry paths,
default certificate and hostname validation, JSON bodies, socket timeouts
of at most 10 seconds, and a 65536-byte response limit. It rejects all
non-200 responses, including redirects, without following them. Errors
are sanitized and treated as uncertain; no automatic retries. Socket
timeouts are per blocking operation, not a global wall-clock deadline.
No dependency or schema change.

Development settings wire the transport; default and testing settings
remain fail-closed. External sandbox activation would require an explicit
separate authorization, development sandbox mode, network opt-in, a valid
sandbox merchant identifier and provider-accepted callback URL. No live
configuration or request was executed; production remains disabled.
Mock mode is unaffected. Provider response code 101 and ambiguous outcomes
remain unresolved rather than assumed successful.


## Exact candidate inventory

- `.env.example`
- `README.md`
- `apps/orders/admin.py`
- `apps/orders/services.py`
- `apps/orders/views.py`
- `config/settings/base.py`
- `config/settings/development.py`
- `config/settings/testing.py`
- `config/urls.py`
- `docs/architecture.md`
- `docs/database-design.md`
- `docs/decisions.md`
- `docs/development-roadmap.md`
- `docs/progress.md`
- `docs/requirements.md`
- `templates/orders/detail.html`
- `templates/orders/history.html`
- `tests/browser/test_controlled.py`
- `tests/test_orders.py`
- `apps/payments/__init__.py`
- `apps/payments/admin.py`
- `apps/payments/apps.py`
- `apps/payments/gateway.py`
- `apps/payments/migrations/0001_initial.py`
- `apps/payments/migrations/0002_financial_guard.py`
- `apps/payments/migrations/__init__.py`
- `apps/payments/models.py`
- `apps/payments/services.py`
- `apps/payments/transport.py`
- `apps/payments/urls.py`
- `apps/payments/views.py`
- `apps/payments/zarinpal.py`
- `docs/phase-7-verification.md`
- `templates/payments/callback.html`
- `templates/payments/mock.html`
- `tests/test_payment_transport.py`
- `tests/test_payments.py`
- `tests/test_zarinpal.py`

Final transport correction execution: 20 new deterministic transport cases;
48 payment/adapter/transport cases passed in 1.83s; complete isolated
PostgreSQL regression 295 passed in 16.80s (no failures or skips).
Django checks, migration consistency, Ruff lint and 130-file formatting,
uv lock consistency and Git whitespace checks passed. These replace the
earlier 275/28 totals as final results; previous concurrency/migration and
frontend evidence remains historical. Browser acceptance remains pending.
38 candidates (19 tracked and 19 untracked); index empty, HEAD 1930025.

## Step 99.1 — checkout refinement
Owner-reported baseline: both migrations applied, no pending migrations,
backup/restoration rehearsal and fingerprint preservation successful;
295 PostgreSQL, 48 payment and 47 Chrome cases passed (Chrome 80.85s).
Manual acceptance 12/16: successful checkout/payment, inventory deduction,
replay, admin inspection and full fulfillment passed; failure/retry,
cancellation, uncertain payment and late reconciliation remain pending.

Source inspection found the three non-success buttons used an undefined
button-secondary class (shared CSS supports button-outline/account-secondary).
They were implicit submit buttons in one form. No server dispatch defect
was established: all four literal outcomes already have service support;
the previous browser test selected by value and did not assert styling,
minimum target size, or visible accessible names. Exact historical pointer
failure cannot be reproduced here. Each action now has its own explicit
CSRF POST form, semantic style, accessible name and full-width target.
No changes to payment financial services. Checkout/customer/address/item/
total cards and payment result notices are scoped to checkout; live cover
images are presentation-only, not included in immutable quotes or snapshots.
Targeted PostgreSQL 91 passed in 7.18s after correcting a display-digit
change that altered the expected escaped address string. Django checks,
migration consistency, Ruff, Tailwind build and whitespace passed.
Focused browser selection 20/47 collected; actual managed execution not
repeated. Owner-local command:
```sh
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'checkout or phase6_responsive_matrix or phase7_mock_payment'
```
The existing manual 16-item checklist remains applicable; four outstanding
checks are not accepted. No owner DB writes or server control performed.
- `.env.example`
- `README.md`
- `apps/orders/admin.py`
- `apps/orders/services.py`
- `apps/orders/views.py`
- `config/settings/base.py`
- `config/settings/development.py`
- `config/settings/testing.py`
- `config/urls.py`
- `docs/architecture.md`
- `docs/database-design.md`
- `docs/decisions.md`
- `docs/development-roadmap.md`
- `docs/progress.md`
- `docs/requirements.md`
- `static/storefront/shopping.css`
- `templates/base.html`
- `templates/orders/checkout.html`
- `templates/orders/detail.html`
- `templates/orders/history.html`
- `tests/browser/test_controlled.py`
- `tests/test_orders.py`
- `apps/payments/__init__.py`
- `apps/payments/admin.py`
- `apps/payments/apps.py`
- `apps/payments/gateway.py`
- `apps/payments/migrations/0001_initial.py`
- `apps/payments/migrations/0002_financial_guard.py`
- `apps/payments/migrations/__init__.py`
- `apps/payments/models.py`
- `apps/payments/services.py`
- `apps/payments/transport.py`
- `apps/payments/urls.py`
- `apps/payments/views.py`
- `apps/payments/zarinpal.py`
- `docs/phase-7-verification.md`
- `templates/components/checkout_delivery.html`
- `templates/components/checkout_item.html`
- `templates/components/checkout_totals.html`
- `templates/payments/callback.html`
- `templates/payments/mock.html`
- `templates/payments/mock_action.html`
- `tests/test_payment_transport.py`
- `tests/test_payments.py`
- `tests/test_zarinpal.py`

## Step 99.2 — navigation and history
Owner acceptance of Step 99.1: 20 browser passed, 27 deselected in
45.07s; visual 10/10 and functional 16/16 passed, including all four mock
outcomes and late reconciliation. No payment service modifications here.

Checkout links use server-evaluated profile and quote eligibility. Cart
and profile links available before registration, address requires complete
profile, review requires valid selected address and fresh shipping/cart
review. Profile/address edits invalidate the stored quote; review GET
recalculates and never registers an order. Existing registered order
recovery retained. Historical stepper exposes only its order-detail
payment/completion link; earlier stages are not editable through it.
Payment remains a POST. History is scoped to customer, uses an aggregate
item count and subqueries for latest payment and reservation eligibility.
Exact reference search normalizes Persian/Arabic digits; status filters
and pagination preserve query parameters. Responsive table becomes cards
without duplicated controls. Pending/reconciliation attempts do not offer
a new payment continuation link.

Fresh targeted PostgreSQL: 93 passed in 8.93s (two added tests).
Django checks, migration consistency, Ruff lint/format (130 files),
Tailwind build and whitespace passed. Focused browser collection 22/48,
26 deselected; actual managed Chrome execution not repeated. Owner-local:
```sh
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'checkout or phase6_responsive_matrix or phase7 or history'
```
Manual: navigate backward and forward through eligible stages, verify
selected address, review refresh, historical noneditable stages, search,
filters, pagination, desktop and mobile history, keyboard and no-JS links.
Pending actual owner execution. No owner database or media writes.

### Step 99.2 candidate inventory

1. `.env.example`
2. `README.md`
3. `apps/orders/admin.py`
4. `apps/orders/services.py`
5. `apps/orders/views.py`
6. `config/settings/base.py`
7. `config/settings/development.py`
8. `config/settings/testing.py`
9. `config/urls.py`
10. `docs/architecture.md`
11. `docs/database-design.md`
12. `docs/decisions.md`
13. `docs/development-roadmap.md`
14. `docs/progress.md`
15. `docs/requirements.md`
16. `static/storefront/shopping.css`
17. `templates/base.html`
18. `templates/components/checkout_step.html`
19. `templates/components/checkout_stepper.html`
20. `templates/orders/checkout.html`
21. `templates/orders/detail.html`
22. `templates/orders/history.html`
23. `templates/shopping/cart.html`
24. `tests/browser/test_controlled.py`
25. `tests/test_orders.py`
26. `apps/payments/__init__.py`
27. `apps/payments/admin.py`
28. `apps/payments/apps.py`
29. `apps/payments/gateway.py`
30. `apps/payments/migrations/0001_initial.py`
31. `apps/payments/migrations/0002_financial_guard.py`
32. `apps/payments/migrations/__init__.py`
33. `apps/payments/models.py`
34. `apps/payments/services.py`
35. `apps/payments/transport.py`
36. `apps/payments/urls.py`
37. `apps/payments/views.py`
38. `apps/payments/zarinpal.py`
39. `docs/phase-7-verification.md`
40. `templates/components/checkout_delivery.html`
41. `templates/components/checkout_item.html`
42. `templates/components/checkout_totals.html`
43. `templates/payments/callback.html`
44. `templates/payments/mock.html`
45. `templates/payments/mock_action.html`
46. `tests/test_payment_transport.py`
47. `tests/test_payments.py`
48. `tests/test_zarinpal.py`

### Step 99.3 — Focused browser locator correction

Owner-confirmed Step 99.2 manual acceptance: **12/12 passed**. The owner-local
focused browser run reported 21 passed, 1 failed and 26 deselected in 48.90s.
The sole failure was a Playwright strict-mode violation in
`test_phase7_history_and_stepper_navigation`: the Persian search button name
matched both the storefront search and the order-history filter form.

The test now scopes the payment filter, exact-name search button and exact-name
reset link to `.order-history form.order-filters`. All original assertions
and ordinary browser interactions remain intact. No application/UI changes
were made.

Fresh managed checks: Ruff lint passed, Ruff formatting passed (130 files),
focused browser collection succeeded (1 selected, 47 deselected), and Git
whitespace verification passed. Browser execution was pending at Step 99.3 implementation; the owner-local rerun is recorded below.

```bash
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k test_phase7_history_and_stepper_navigation
```


## Step 100 — Final local closure and Git checkpoint preparation

Owner accepted Step 99.3: `test_phase7_history_and_stepper_navigation`
passed, 47 deselected, in 3.24s. The Step 99.2 initial run had 21 passes,
one locator failure and 26 deselected in 48.90s. The corrected rerun closes
that failure: combined focused acceptance is 22/22, not one uninterrupted
run or a fresh execution of the entire 48-case collection.

| Verification | Actual result |
| --- | --- |
| Full Phase 7 PostgreSQL regression | 295/295 passed (16.80s historical) |
| Payment/adapter/transport selection | 48/48 passed (overlapping) |
| Original owner-local Chrome regression | 47/47 passed (80.85s) |
| Step 99.1 targeted PostgreSQL | 91/91 passed (7.18s) |
| Step 99.1 focused Chrome | 20/20 passed, 27 deselected (45.07s) |
| Step 99.1 visual acceptance | 10/10 passed |
| Phase 7 functional acceptance | 16/16 passed |
| Step 99.2 targeted PostgreSQL | 93/93 passed (8.93s) |
| Step 99.2 manual acceptance | 12/12 passed |
| Step 99.2 initial Chrome | 21 passed, 1 failed, 26 deselected (48.90s) |
| Step 99.3 corrected Chrome | 1 passed, 47 deselected (3.24s) |

These are historical managed or owner-reported results, not Step 100
executions. Overlapping selections are not additional unique test cases.
Owner-local Step 98 backup, restoration rehearsal, application of
payments.0001_initial and payments.0002_financial_guard, no pending
migrations and application fingerprint preservation were reported successful.
No backup, restoration, database query or migration was repeated in Step 100.
The actively used development database is not expected to match obsolete
pre-acceptance fingerprints.

### Final architecture and operational boundaries

Payment attempts preserve immutable integer Toman amounts; the Zarinpal
adapter converts to Rial once at the provider boundary. Durable initiation,
authority-based callback lookup, server-side verification, transaction
locking and database history guards protect financial records. Verified
payment with valid reservations atomically consumes reservations, deducts
physical stock once and enables fulfillment. Cancellation or expiration
races and late verified funds that cannot be safely fulfilled require
reconciliation; unresolved attempts block unsafe retries. Definitive failed
or cancelled attempts may be retried only when eligible. The Persian
administration exposes read-only financial history and verified fulfillment
eligibility. Customer payment and checkout templates provide truthful status
and four mock outcomes, prerequisite-gated stepper links and responsive
order history with digit-normalized reference search, filters and pagination.

Normal local startup (existing development database and applied migrations):

```sh
PAYMENT_MODE=mock ZARINPAL_NETWORK_ENABLED=0 uv run --locked python manage.py runserver 127.0.0.1:8000
```

External network activation remains disabled; production mode prohibited.
Genuine sandbox payment verification, valid sandbox credentials and
provider-accepted callback connectivity require separate authorization.
Minimum-amount documentation discrepancy and conservative code 101
handling remain as documented above; inquiry does not establish settlement.
Ambiguous outcomes require reconciliation, not automatic retries or refunds.
Phase 9 physical native-select keyboard, screen-reader, manual no-JS and
comprehensive accessibility/performance deferrals remain unperformed;
earlier separately outstanding manual items remain documented.

Local Phase 7 implementation and owner acceptance are complete. Commercial
payment and production deployment readiness are not established. Git
checkpoint pending owner execution; Phase 8 not begun.
