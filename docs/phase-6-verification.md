# Phase 6 recovery verification

Original baseline main 4a3c9c8 clean, 174 PostgreSQL passed in 10.15s. Original `/tmp/gj6-before` recovered; `/tmp/gj6-recovery` and `/tmp/gj6-after` match all 13 catalog, 5 shopping, 4 customer/address/geography groups and media fingerprints (only informational model import count differs from original). 100 demo products, zero missing files. No owner DB migrations applied. Interrupted transport recovered; existing order/shipping migrations preserved, checkout/views/templates/admin added. Fixed invalid product SKU attribute and reservation-aware pagination N+1 using subquery annotation.

Fresh result: 179 PostgreSQL passed 10.20s; 12 separately selected concurrency passed 1.42s; Node 2 passed; driver smoke 1 passed 1.36s; 17 browser cases collected, new checkout case blocked at Chrome launch SIGABRT/kill EPERM, no interaction/width measurements. Existing Phase 5 owner browser evidence historical. Django check, migration consistency, Ruff (110 files), uv lock, npm consistency/build, Compose, static resolution, collectstatic, whitespace and dry run passed. Pending additive orders.0001_initial and shipping.0003_cityrate_provincerate. No dependency changes. Browser command: `uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short`.

Remaining work: comprehensive Step 93 regression/security/concurrency cases (duplicate, multi-variant, expiration race, rollback, ownership, CSRF, admin), browser and responsive matrix, admin inventory availability presentation, full lifecycle controls and audit, immutable database history protections, complete checkout summary/progression and localization. Not ready for Phase 6I. No Phase 7 or Git staging.

Candidate inventory:
README.md
apps/cart/services.py
apps/cart/views.py
apps/catalog/queries.py
apps/catalog/services.py
apps/catalog/views.py
apps/orders/__init__.py
apps/orders/admin.py
apps/orders/apps.py
apps/orders/management/__init__.py
apps/orders/management/commands/__init__.py
apps/orders/management/commands/expire_orders.py
apps/orders/migrations/0001_initial.py
apps/orders/migrations/__init__.py
apps/orders/models.py
apps/orders/services.py
apps/orders/urls.py
apps/orders/views.py
apps/shipping/admin.py
apps/shipping/migrations/0003_cityrate_provincerate.py
apps/shipping/models.py
apps/shipping/services.py
config/settings/base.py
config/urls.py
docs/architecture.md
docs/database-design.md
docs/decisions.md
docs/development-roadmap.md
docs/phase-6-design-specification.md
docs/phase-6-verification.md
docs/progress.md
docs/requirements.md
templates/accounts/account_layout.html
templates/orders/checkout.html
templates/orders/detail.html
templates/orders/history.html
templates/shopping/cart.html
tests/browser/test_controlled.py
tests/test_orders.py

## Transactional hardening continuation

192 PostgreSQL passed in 10.92s final (earlier 11.30s); 16 concurrency passed in 1.77s; 2 Node passed; driver smoke 1 passed in 1.28s; browser collection 17. Managed Chrome restriction unchanged, not retried. Added immutable history triggers, configuration SHARE locks, quote binding, durable retry before profile progression, expired-order presentation, geography enhancement and reservation inline information. Tests cover commercial update rejection, allowed cancellation, rollback injection at items/reservations/history/cart deletion, duplicate confirmation, concurrent rate update/override insertion, cancel/expiry, IDOR and enforced CSRF. Final original and recovery fingerprints identical except original informational model count. No development migrations applied. Added reversible orders.0002_history_protection; existing migrations unchanged. Django check, migration consistency/plan, Ruff, uv, npm/build, Node syntax, static and collectstatic, Compose, whitespace, demo dry run passed. Remaining gaps: full Step 93 concurrency matrix, stronger progression, full admin lifecycle permissions and metadata, Jalali dates, controlled browser expansion/measurement and complete security permutations. No owner acceptance yet.

Updated candidate inventory:
README.md
apps/cart/services.py
apps/cart/views.py
apps/catalog/queries.py
apps/catalog/services.py
apps/catalog/views.py
apps/orders/__init__.py
apps/orders/admin.py
apps/orders/apps.py
apps/orders/management/__init__.py
apps/orders/management/commands/__init__.py
apps/orders/management/commands/expire_orders.py
apps/orders/migrations/0001_initial.py
apps/orders/migrations/0002_history_protection.py
apps/orders/migrations/__init__.py
apps/orders/models.py
apps/orders/services.py
apps/orders/urls.py
apps/orders/views.py
apps/shipping/admin.py
apps/shipping/migrations/0003_cityrate_provincerate.py
apps/shipping/models.py
apps/shipping/services.py
config/settings/base.py
config/urls.py
docs/architecture.md
docs/database-design.md
docs/decisions.md
docs/development-roadmap.md
docs/phase-6-design-specification.md
docs/phase-6-verification.md
docs/progress.md
docs/requirements.md
templates/accounts/account_layout.html
templates/orders/checkout.html
templates/orders/detail.html
templates/orders/history.html
templates/shopping/cart.html
tests/browser/test_controlled.py
tests/test_orders.py

## Scope-freeze continuation (2026-12-05)

202 regression passed in 12.07s; 18 separate concurrency passed in 2.17s; Node 2 passed; integration smoke 1 passed in 1.49s; 18 browser cases collected. Added Jalali display conversion and Tehran midnight test, paid-only sequential fulfillment actions (no payment override), tracking/notes editing, annotated reservation-aware admin stock columns/filters, stale price/quantity/address/threshold/destination/product tests, historical deletion rejection, overlapping reverse-order multi-variant race and stock-reduction race, durable HTTP replay after session state cleared. New browser case prepares stale quote and replay, history, focus and eight-width overflow/summary checks. Managed Chrome restriction unchanged; browser interactions not executed. Full technical checks passed (Ruff 115 files, no migration changes, three pending migrations); original and recovery fingerprints identical, 100 demo products, zero missing media. No dependency changes. Remaining: complete remaining concurrency and rollback permutations, controlled response-loss and address/browser matrix, full admin permission/security scenarios, responsive measurements beyond overflow/visibility, migration reverse test. Phase 6I not ready. Least-privilege production DB roles must deny TRUNCATE and schema changes; trigger guards do not constrain privileged administrators.

Current inventory:
README.md
apps/cart/services.py
apps/cart/views.py
apps/catalog/admin.py
apps/catalog/queries.py
apps/catalog/services.py
apps/catalog/views.py
apps/orders/__init__.py
apps/orders/admin.py
apps/orders/apps.py
apps/orders/dates.py
apps/orders/management/__init__.py
apps/orders/management/commands/__init__.py
apps/orders/management/commands/expire_orders.py
apps/orders/migrations/0001_initial.py
apps/orders/migrations/0002_history_protection.py
apps/orders/migrations/__init__.py
apps/orders/models.py
apps/orders/services.py
apps/orders/templatetags/__init__.py
apps/orders/templatetags/order_dates.py
apps/orders/urls.py
apps/orders/views.py
apps/shipping/admin.py
apps/shipping/migrations/0003_cityrate_provincerate.py
apps/shipping/models.py
apps/shipping/services.py
config/settings/base.py
config/urls.py
docs/architecture.md
docs/database-design.md
docs/decisions.md
docs/development-roadmap.md
docs/phase-6-design-specification.md
docs/phase-6-verification.md
docs/progress.md
docs/requirements.md
templates/accounts/account_layout.html
templates/orders/checkout.html
templates/orders/detail.html
templates/orders/history.html
templates/shopping/cart.html
tests/browser/test_controlled.py
tests/test_orders.py

## Step 94.5 backend recovery (2026-12-05)

Execution recovered; the interrupted CSRF correction had not persisted. Restored rendered-form session CSRF token retrieval. Valid-token foreign cancellation returned 404, absent token 403. This exposed a missing explicit change-permission declaration on order admin actions; corrected all five. Added UUID type validation and lock-prefix collision verification. Targeted orders 50 passed in 3.89s; full PostgreSQL 224 passed in 12.73s; concurrency subset 26 passed in 2.87s (overlaps regression); driver smoke 1 passed in 1.31s; Node 2 passed; browser collection 18. No new managed Chrome attempt. Prior 202 and interrupted targeted results remain historical.

Coverage map (all named cases passed in final regression):
- Inventory quantity race: test_concurrent_multiple_quantities; final unit, reversed multi-variant order and stock reduction: test_concurrent_last_unit, test_concurrent_overlapping_orders, test_concurrent_stock_reduction.
- Repeated expiry and cancel race: test_concurrent_expiration_repeated, test_concurrent_cancel_expire; cart race: test_concurrent_cart_mutation_order.
- Duplicate/replay: test_concurrent_duplicate_confirmation, test_checkout_http; concurrent cross-account UUID: test_concurrent_cross_account_token; malformed UUID, conflicting digest and shared prefix: test_token_identity_validation_and_collision.
- Shipping update/insert: test_concurrent_shipping_change; delete/disable/override removal/destination: test_concurrent_shipping_removal.
- Rollback: test_order_rollback and test_multiline_rollback_retry (order, second item/reservation, partial cart, final history; same-token retry, saved/wishlist preserved).
- Stale quote: test_quote_changes, test_remaining_quote_changes, test_stale_quote_and_expiry; reconfirm/forged money/profile/foreign address: test_checkout_progression_and_reconfirmation; session binding/missing digest: test_cross_account_quote_and_bad_progression.
- Ownership/CSRF/cache/escaping/ordinary staff: test_order_ownership_and_csrf, test_checkout_security_remaining; lifecycle and deletion: test_paid_lifecycle_and_history_delete; snapshot fields: test_snapshot_guard. Existing test_customer_sign_in_csrf_session_binding_and_safe_redirect, test_staff_password_and_otp_sessions_coexist, test_invalid_quantities retained.
- Migration reversal/reapply: test_history_migration_reverse_reapply in isolated PostgreSQL test DB. Four triggers present, absent on reversal, restored, existing order and variant preserved, cancellation allowed. Does not independently inspect function catalog or all unrelated objects. TRUNCATE/privileged schema owners outside row trigger boundary; least-privilege production roles required.

Django checks, migration consistency/plan, Ruff (115 files), uv lock, npm consistency/build, JS syntax, static resolution, isolated collectstatic, Compose, whitespace, demo dry run passed. Original, previous Step 94.5 and fresh recovery fingerprints matched all existing groups/media; 100 demo products, zero missing media. Three existing pending migrations unchanged, no development migration or dependency change. Representative ignore checks passed; targeted private-key/token signature scan no matches (not exhaustive). 44 candidates unchanged, index empty, main 4a3c9c8. Admin localization/browser expansion remain separate; no Phase 6I or Phase 7.

Exact candidate inventory:
README.md
apps/cart/services.py
apps/cart/views.py
apps/catalog/admin.py
apps/catalog/queries.py
apps/catalog/services.py
apps/catalog/views.py
apps/orders/__init__.py
apps/orders/admin.py
apps/orders/apps.py
apps/orders/dates.py
apps/orders/management/__init__.py
apps/orders/management/commands/__init__.py
apps/orders/management/commands/expire_orders.py
apps/orders/migrations/0001_initial.py
apps/orders/migrations/0002_history_protection.py
apps/orders/migrations/__init__.py
apps/orders/models.py
apps/orders/services.py
apps/orders/templatetags/__init__.py
apps/orders/templatetags/order_dates.py
apps/orders/urls.py
apps/orders/views.py
apps/shipping/admin.py
apps/shipping/migrations/0003_cityrate_provincerate.py
apps/shipping/models.py
apps/shipping/services.py
config/settings/base.py
config/urls.py
docs/architecture.md
docs/database-design.md
docs/decisions.md
docs/development-roadmap.md
docs/phase-6-design-specification.md
docs/phase-6-verification.md
docs/progress.md
docs/requirements.md
templates/accounts/account_layout.html
templates/orders/checkout.html
templates/orders/detail.html
templates/orders/history.html
templates/shopping/cart.html
tests/browser/test_controlled.py
tests/test_orders.py

### Step 94.6.2–94.6.3 recovery and verification

Recovered the actual repository and the original Step 94.6 baseline /tmp/gj946-before. The interrupted run had no final result. Final PostgreSQL regression 237 passed in 12.80s; separate concurrent selection 32 passed in 3.18s; targeted administration/localization/fingerprint 14 passed in 0.75s; isolated migration reversal 1 passed in 0.51s (overlapping regression). Node 2 passed; Django–Playwright driver smoke 1 passed in 1.28s; 18 browser cases collected, interaction assertions deferred. Django check, migration consistency/plan, Ruff (116 files), uv lock, npm dependency/build, JS syntax, static resolution, isolated collectstatic, Compose and whitespace checks passed; demo dry run 100 existing, no additions or conflicts. npm issued an http-proxy config deprecation warning.

Tests: test_order_admin_presentation and test_admin_permissions_and_inventory cover rendered sections, search, active reservation filter, customer/detail/history dates, commercial amounts, metadata edits, ignored forged payment/total, view-only staff and rejected unpaid action, annotated inventory and no extra queries during display, stock reduction protection and released stock. Existing test_paid_lifecycle_and_history_delete and concurrent inventory/expiration tests remain passing. test_jalali_boundary and test_jalali_reference_dates cover Tehran midnight, Nowruz, Esfand leap and ordinary endings, month boundaries, Gregorian leap day, Persian digits and null. Calendar coverage is selected contemporary dates, not certification of a continuous range. Multi-page order-admin pagination and a dedicated expired-reservation admin rendering assertion were not separately established.

test_history_migration_reverse_reapply confirms public.gj_protect_order_history() and four triggers disappear on reverse and restore on forward; remaining public-schema inventory matches, existing order and variant survive. test_fingerprint_readonly_and_media confirms repeatability, 22 groups, media content sensitivity, missing-media detection, demo counts and PostgreSQL write rejection within read-only transaction.

Fresh final fingerprint report equals the original Step 94.6 baseline byte-for-byte: catalog 13/13, shopping 5/5, account/address/geography 4/4, referenced media identical, 100 demo products, zero missing. Original pre-Phase 6 methodology and complete values were unavailable and are an accepted historical limitation; prior comparison reports retained. No owner migrations applied, no dependency changes. Pending orders.0001, orders.0002, shipping.0003. Browser preparation remains Step 94.7.

### Step 94.6.4 — narrow closure

- test_admin_order_pagination: six orders, temporary page size two, all pages
  rendered without duplicate/omitted IDs, navigation, customer search and
  active-reservation filter, view-only permissions and denied POST. Passed.
- test_admin_expired_reservation_rendering: active, expired-unreconciled and
  released states, physical stock unchanged, reservation-aware quantities
  and filter, rendered expiration time. Initial test exposed misleading
  active label in order inline; fixed effective-state presentation there and
  on reservation admin, without mutation or cleanup dependency. Passed.
- test_jalali_full_range_against_icu: 36,890 UTC-noon dates inclusive from
  2000-01-01 to 2100-12-31, zero discrepancies (Node v24.22.3, ICU 79.1,
  Intl.DateTimeFormat en-u-ca-persian, explicit Asia/Tehran; oracle calendar
  checked). Covers all day/month/year transitions and Gregorian 2100
  non-leap century. ICU convention agreement, not an astronomical or
  official-calendar prediction; Node is existing test infrastructure,
  test skips explicitly if absent. Original reference cases retained.

Final PostgreSQL regression 240 passed in 14.76s, no failures/skips.
Separate selection `pytest -q tests --ignore=tests/browser -k concurrent`:
32 passed in 3.14s (208 deselected). Actual concurrent cases: catalog 1,
catalog admin 1, accounts 4, orders 15, shopping 11, including parameterized
cases. All exercise concurrent workers or a worker competing with the main
transaction; no standalone sequential supporting cases in this selection.
This overlaps the full regression, not an additional unique total.
Targeted `tests/test_orders.py -k 'admin or jalali or fingerprint'`: 17
passed in 2.43s, including the fingerprint test. Independent history migration
reversal/reapplication 1 passed in 0.52s. Node 2 passed (58.62ms);
Django–Playwright driver/ORM smoke 1 passed in 1.24s; 18 browser tests
collected in 0.02s, 17 interaction cases not executed in this step.
Django check, migration consistency/plan, Ruff lint/format (116 files),
uv lock, npm consistency/build, JS syntax, static resolution, isolated
collectstatic, Git whitespace, Compose, demo dry run all passed.
Demo dry run 0 new, 100 existing, 0 skipped/conflicts. npm http-proxy
deprecation warning remains nonblocking.

Original Step 94.6 fingerprint /tmp/gj946-before and final /tmp/gj9464-after
matched byte-for-byte: all 22 groups, referenced media, 100 demo products,
zero missing media. Historical pre-Phase 6 limitation unchanged.
No owner migrations applied; orders.0001, orders.0002 and shipping.0003
remain pending. No new dependencies or lockfile changes.

Final staging inventory: verified 20 modified tracked and 25 untracked
nonignored paths (45 total). The preceding displayed list omitted no path
when counted directly against Git; tracked list contains 20 including
tests/browser/test_controlled.py. All additions for this narrow closure
are edits to existing candidates, no new paths. Index empty.

Modified tracked:
- `README.md`
- `apps/cart/services.py`
- `apps/cart/views.py`
- `apps/catalog/admin.py`
- `apps/catalog/queries.py`
- `apps/catalog/services.py`
- `apps/catalog/views.py`
- `apps/shipping/admin.py`
- `apps/shipping/models.py`
- `config/settings/base.py`
- `config/urls.py`
- `docs/architecture.md`
- `docs/database-design.md`
- `docs/decisions.md`
- `docs/development-roadmap.md`
- `docs/progress.md`
- `docs/requirements.md`
- `templates/accounts/account_layout.html`
- `templates/shopping/cart.html`
- `tests/browser/test_controlled.py`

Untracked nonignored:
- `apps/orders/__init__.py`
- `apps/orders/admin.py`
- `apps/orders/apps.py`
- `apps/orders/dates.py`
- `apps/orders/management/__init__.py`
- `apps/orders/management/commands/__init__.py`
- `apps/orders/management/commands/expire_orders.py`
- `apps/orders/migrations/0001_initial.py`
- `apps/orders/migrations/0002_history_protection.py`
- `apps/orders/migrations/__init__.py`
- `apps/orders/models.py`
- `apps/orders/services.py`
- `apps/orders/templatetags/__init__.py`
- `apps/orders/templatetags/order_dates.py`
- `apps/orders/urls.py`
- `apps/orders/views.py`
- `apps/shipping/migrations/0003_cityrate_provincerate.py`
- `apps/shipping/services.py`
- `docs/phase-6-design-specification.md`
- `docs/phase-6-verification.md`
- `scripts/verification/fingerprint.py`
- `templates/orders/checkout.html`
- `templates/orders/detail.html`
- `templates/orders/history.html`
- `tests/test_orders.py`

### Step 94.7.3 — checkout browser preparation checkpoint

Existing 18 cases retained: controlled OTP counts, failures and replay,
no-JS OTP, shopping and variable selection, cart transport/coordination,
keyboard modal, checkout no-JS and checkout review/retry/responsive, live
server ORM/driver smoke. Reused site fixture (test OTP stub, temporary media),
transactional PostgreSQL, per-test context and synchronous ORM worker.
New tests in tests/browser/test_controlled.py:
- test_checkout_guest_authentication_and_profile: guest quantity, checkout
  redirect, OTP return, merged persistent cart, admin password isolation,
  required names, optional email, verified mobile, back navigation and
  incomplete review redirect.
- test_checkout_address_create_edit_and_geography: owned/default address,
  foreign address exclusion/rejection, dependent city refresh, invalid
  postal code, Persian/Arabic digit normalization, leading zero, edit and
  return.
- test_checkout_shipping_review[province/city/free/disabled/missing]:
  fee, discount, subtotal, payable, review and unavailable-rate messages.
- test_checkout_stale_quote_reconfirmation[price/quantity/address/shipping/availability]:
  rejection, preserved cart, zero orders/reservations, revised quote and
  explicit successful confirmation. Backend test_quote_changes,
  test_remaining_quote_changes, test_checkout_progression_and_reconfirmation
  retain wider security/quote permutations.

Source inspection found verified mobile absent from checkout profile; added
read-only Persian-digit display in templates/orders/checkout.html, no new
field or progression change. Full PostgreSQL regression 240 passed in
14.25s; Ruff lint/format (116 files), Django checks, migration consistency,
whitespace passed. Driver smoke 1 passed in 1.32s; 30 cases collected in
0.02s, 12 additional cases, interactions not executed (established managed
Chrome SIGABRT/EPERM restriction not retried). Before/after fingerprints
/tmp/gj9473-before and /tmp/gj9473-after match original /tmp/gj946-before
byte-for-byte; 22 groups, media, 100 demo products, zero missing.
45 candidates unchanged, empty index, no migration/dependency changes.

Owner-local from repository root with healthy Compose PostgreSQL and
installed Chrome:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'checkout_guest_authentication or checkout_address_create or checkout_shipping_review or checkout_stale_quote'
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
Fixtures migrate isolated test DB, not development. New scenarios collected
only; owner-local interaction verification pending. Remaining Step 94.7.4
order lifecycle/admin and 94.7.5 responsive/accessibility/no-JS closure;
no Phase 6I request or Phase 7.

### Step 94.7.3.2 — targeted owner-local failure correction

Owner-local focused Chrome run: 10 passed, 2 failed, 18 deselected in
47.55s. Guest checkout attempted to fill the intentionally hidden purchase
quantity input after JS enhancement; now clicks the visible increment button,
checks visible quantity and synchronized submitted quantity (both 2), and
submits the normal form. Availability stale-quote case matched both global
toast and persistent inline alert; now scopes to the direct alert paragraph in
the checkout account card and checks visibility and exact Persian text.
Remaining assertions unchanged. Global and inline feedback serve distinct
transient/persistent purposes, but identical assertive alerts may cause
duplicate screen-reader announcements; actual assistive technology behavior
was not measured. No global notification or application source changes in
this narrow correction; targeted accessibility assessment remains Step
94.7.5. Favicon warning unrelated, unchanged.

Managed checks: Ruff lint passed, format check 116 files passed, 30 browser
cases collected in 0.04s, Git whitespace passed, fresh fingerprint matched
original /tmp/gj946-before byte-for-byte (22 groups, media, 100 demo
products, zero missing). 45 candidates, empty index, no dependency or
migration changes. Owner-local rerun required:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'checkout_guest_authentication or checkout_address_create or checkout_shipping_review or checkout_stale_quote'
No Chrome launch retry in managed environment; no non-browser rerun required
because application source unchanged. Prior ten passing cases preserved.

### Step 94.7.4 — order lifecycle and administrative browser preparation

Owner-local Step 94.7.3 acceptance: focused 12 passed, 18 deselected in
18.69s; complete 30 passed in 38.11s, zero reported failures/skips. Both
previous failures resolved. Step 94.7.3 accepted and closed.

New cases in tests/browser/test_controlled.py:
- test_order_lifecycle_duplicate_and_lost_response[False/True]: native
  double-click and submission guard, intercepted POST forwarded via
  route.fetch(max_redirects=0), response delivered or aborted after server
  success; exact request count, original-token browser API retries,
  identical order reference, quantities, reservation, converted cart and
  preserved wishlist/saved items; pending detail snapshots and subsequent
  catalog/address change. Lost-response recovery uses explicit API replay;
  native browser error/reload UX is not independently verified.
- test_order_lifecycle_history_cancellation_and_expiration: empty history,
  21 owned orders plus foreign order, two pages, stable ordering, foreign
  detail denial, dialog dismissal/confirmation, released reservation,
  duplicate cancellation, preserved shopping, clock-controlled expiry
  and reconciliation.
- test_order_admin_lifecycle_and_snapshots: password login, pagination,
  reference/Persian digits/mobile search, filters, immutable snapshot
  display, notes/tracking edits, unpaid transition rejection, test-only
  paid transitions/history, released and expired-unreconciled reservation,
  inventory quantities.
- test_order_admin_browser_permissions: view-only and unrelated staff,
  denied metadata POST, action visibility and customer/admin isolation.

Source inspection exposed omitted identity, variation, original price and
active reservation information in customer detail; included historical
snapshot fields and postal code. Reused existing data-confirm-form
submission guard for checkout confirmation; added Persian cancellation
success feedback when cancelled. No changes to transactional services.
Existing duplicate global/inline alert announcement concern remains for
94.7.5; not resolved here.

Managed complete regression 240 passed in 15.48s; Ruff lint/format
116 files, Django check, migration consistency and Git whitespace passed.
35 browser cases collected in 0.05s; ORM/driver smoke 1 passed in 1.33s.
Five new interaction cases not executed; managed Chrome SIGABRT/EPERM
restriction not retried. Owner-local from repository root:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'order_lifecycle or order_admin'
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
    uv run --locked pytest -vv tests/browser --browser chromium --browser-channel chrome --tb=long -k 'order_lifecycle or order_admin'

Fresh /tmp/gj9474-before and /tmp/gj9474-after matched original
/tmp/gj946-before byte-for-byte (22 groups, media, 100 demo products,
zero missing). No migrations/dependencies changed or owner migrations
applied. 45 candidates remain, empty index. Modified existing candidates:
tests/browser/test_controlled.py, templates/orders/detail.html,
templates/orders/checkout.html, apps/orders/views.py, this report.
Step 94.7.5 responsive/accessibility/no-JS closure deferred, no Phase 7.

Exact current candidate inventory:
 1. README.md
 2. apps/cart/services.py
 3. apps/cart/views.py
 4. apps/catalog/admin.py
 5. apps/catalog/queries.py
 6. apps/catalog/services.py
 7. apps/catalog/views.py
 8. apps/orders/__init__.py
 9. apps/orders/admin.py
10. apps/orders/apps.py
11. apps/orders/dates.py
12. apps/orders/management/__init__.py
13. apps/orders/management/commands/__init__.py
14. apps/orders/management/commands/expire_orders.py
15. apps/orders/migrations/0001_initial.py
16. apps/orders/migrations/0002_history_protection.py
17. apps/orders/migrations/__init__.py
18. apps/orders/models.py
19. apps/orders/services.py
20. apps/orders/templatetags/__init__.py
21. apps/orders/templatetags/order_dates.py
22. apps/orders/urls.py
23. apps/orders/views.py
24. apps/shipping/admin.py
25. apps/shipping/migrations/0003_cityrate_provincerate.py
26. apps/shipping/models.py
27. apps/shipping/services.py
28. config/settings/base.py
29. config/urls.py
30. docs/architecture.md
31. docs/database-design.md
32. docs/decisions.md
33. docs/development-roadmap.md
34. docs/phase-6-design-specification.md
35. docs/phase-6-verification.md
36. docs/progress.md
37. docs/requirements.md
38. scripts/verification/fingerprint.py
39. templates/accounts/account_layout.html
40. templates/orders/checkout.html
41. templates/orders/detail.html
42. templates/orders/history.html
43. templates/shopping/cart.html
44. tests/browser/test_controlled.py
45. tests/test_orders.py

### Step 94.7.4.2 — administrative link correction

Owner-local focused execution: 4 passed, 1 failed, 30 deselected in 40.39s.
Duplicate confirmation, original-token response-loss replay, customer history/
cancellation/expiration and admin permission cases passed. Admin lifecycle
case timed out at exact bare change-URL selector after filtered changelist.
Installed Django admin_list.items_for_result calls add_preserved_filters;
ModelAdmin.get_preserved_filters serializes active GET parameters into
_changelist_filters. Thus exact bare href (and subsequent exact bare URL
assertion) is incompatible with normal filtered detail navigation. Target
fixture is latest order, pending and actively reserved; no evidence of
application exclusion. Updated selector to unique Persian reference link
inside result rows, verify visibility, reversed pathname, exact decoded
filter parameters, click link and verify resulting pathname/query.
Actual failing browser DOM not available managed; owner retest will confirm.
All other assertions preserved; application source unchanged.

Ruff lint and formatting (116 files), whitespace and collection (35 in
0.06s) passed. Fresh /tmp/gj94742-after matched /tmp/gj946-before and
/tmp/gj9474-before byte-for-byte; 22 groups, media, 100 demo products,
zero missing. 45 candidates, index empty, no dependencies/migrations
changed. Historical regression 240 passed in 15.48s retained; no new
application change requiring rerun. Owner-local:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k order_admin_lifecycle_and_snapshots
Remaining native customer-facing response-loss UX and potential duplicate
screen-reader alerts remain open; no next batch begun. Favicon unchanged.

### Step 94.7.4.4 — customer-facing response-loss recovery

Owner-local 94.7.4.3: 5 passed, 30 deselected in 12.47s; complete 35
passed in 55.70s (zero reported failures/skips), accepted. Existing POST
replay cases retained. Source inspection: native failed navigation can
leave an uncertain result; back/forward restoration resets disabled button
via pageshow but may reload review; previously GET review recalculated
against converted empty cart rather than recovering committed order.
Native browser reload/resubmission behavior varies and is not assumed.
Added owner/token/digest scoped read-only recovery on review GET before
progression; if no committed order, normal review issues fresh quote.
Persian guidance on review links to order history and advises revisiting
review before resubmitting; no automatic POST, public token or payment.
Existing selection of address clears quote; history remains fallback if
session quote is absent.

New test_order_customer_navigation_recovery[True/False] in controlled
browser suite: real submit, intercept POST, forward via route.fetch
(max_redirects=0) only for committed case, collect 302 then abort; other
case aborts before forwarding. Wait for requestfailed, count intercepts,
assert committed or untouched DB respectively, navigate normally to known
review URL (not order ID/token), confirm original destination or explicit
normal confirmation, check order, item/reservation quantities, totals,
pending states, cart, wishlist/saved and single history; revisit again
without creating another order. Actual interaction pending owner-local.
New non-browser test_checkout_review_navigation_recovers_committed_order
covers precommit revisit, committed redirect, no duplicates and foreign
session quote/ownership rejection.

Initial overlapping pytest runs collided on the shared isolated test DB
(database dropped/duplicate content types/deadlock); reran sequentially:
241 PostgreSQL passed in 15.96s after final changes. Ruff lint/format
116 files, Django check, migration consistency, whitespace passed; 37
browser collected in 0.05s, ORM/driver smoke 1 passed in 1.34s. No JS change.
Fresh /tmp/gj94744-before and /tmp/gj94744-after match original
/tmp/gj946-before byte-for-byte: 22 groups, media, 100 demo products, zero
missing. No dependency or migration changes; empty index, 45 candidates,
same numbered inventory as 94.7.4 above. Modified existing candidates:
apps/orders/views.py, templates/orders/checkout.html,
tests/browser/test_controlled.py, tests/test_orders.py,
docs/phase-6-design-specification.md and this report.

Owner-local:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k order_customer_navigation_recovery
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
    uv run --locked pytest -vv tests/browser --browser chromium --browser-channel chrome --tb=long -k order_customer_navigation_recovery
Managed Chrome restriction not retried; native browser back/reload behavior
not independently certified; tests use normal address-bar revisit.
Duplicate screen-reader alert concern stays open for 94.7.5, not begun.

### Step 94.7.5 — responsive/accessibility/no-JS preparation

Owner-local 94.7.4.5: 2 passed, 35 deselected in 5.11s; complete 37
passed in 49.74s, zero reported failures/skips. Step 94.7.4 accepted.
Existing 37 cases retained. New controlled tests:
- test_phase6_responsive_matrix: profile, address selection, new/edit
  address, shipping, review, confirmation, history, detail, open dialog;
  each at 320x640, 375x812, 390x844, 768x1024, 1024x768, 1280x800,
  1440x900, 1920x1080. 80 planned combinations, printed per combination
  with pytest -s. Checks overflow, actual rectangles, RTL, grid placement,
  form/control containment, modal bounds, primary-action dimensions and
  hit testing after scrolling, mobile nav target dimensions. Long address
  fixture. No actual measurements executed in managed environment.
- test_phase6_keyboard_reduced_motion: profile label/focus order,
  keyboard progression, radio choice, confirmation, dialog autofocus,
  tab containment, Escape/restoration and keyboard cancellation; reduced
  motion computed transition check. Existing address and OTP tests retained.
- test_phase6_single_checkout_alert: unavailable confirmation, one
  persistent assertive alert with exact message, no order creation.
- test_phase6_no_js_guest_address_recovery: guest cart, OTP, profile,
  address creation, server province/city fallback, postal validation,
  edit, shipping/review, confirmation, GET recovery, history and cancellation.
  Existing no-JS checkout test covers existing address.

Source inspection: identical confirmation/review errors were independently
emitted as global role=alert and inline role=alert. Delay global error
until review outcome known; suppress only identical inline duplicate,
retain distinct or recoverable quote errors. Existing notifications and
HTMX initialization untouched. This is DOM-level correction, actual
screen-reader announcements pending manual verification. Checkout
address selection labels now provide 44px effective targets, edit links
reuse account-secondary; scoped wrapping/min-width rules reduce intrinsic
overflow risks. Actual responsive behavior pending. No new JS/dependencies.

Final PostgreSQL 241 passed in 15.55s; Ruff lint/format 116 files, Django
check, migration consistency, whitespace passed; 41 browser collected
in 0.06s; ORM/driver smoke 1 passed in 1.33s. npm consistency, Tailwind
build, JS syntax and static resolution passed; Node 2 passed. Managed
Chrome SIGABRT/EPERM not retried. Fresh /tmp/gj9475-before and
/tmp/gj9475-after match original /tmp/gj946-before byte-for-byte:
22 groups, media, 100 demo products, zero missing. No migration/dependency
changes or development migrations applied. Empty index, 46 candidates
(previous 45 plus static/storefront/shopping.css).

Owner-local sequential commands, from repository root:
    uv run --locked pytest -q -s tests/browser --browser chromium --browser-channel chrome --tb=short -k phase6_responsive_matrix
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k phase6_keyboard_reduced_motion
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k phase6_single_checkout_alert
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k phase6_no_js_guest_address_recovery
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
    uv run --locked pytest -vv -s tests/browser --browser chromium --browser-channel chrome --tb=long -k phase6_
Each focused selection 1 case; total 41. Actual interactions pending.

Later manual checklist (not requested for execution yet):
- [ ] Mobile 320/375/390: full checkout, no clipping, reachable actions.
- [ ] Tablet 768/1024: summary and address forms contained.
- [ ] Desktop 1280/1440/1920: two-column review, readable RTL.
- [ ] Invalid names/postal code: persistent Persian error and correction.
- [ ] Summary/order detail: Persian amounts, reference, Jalali dates.
- [ ] Keyboard: labels, visible focus, address controls, review and submit.
- [ ] Cancellation: initial focus, Escape, dismissal and confirmed action.
- [ ] Reduced motion: usable workflow and readable feedback.
- [ ] Uncertain confirmation: review revisit recovers original order.
- [ ] Screen reader: verify single announcement on unavailable confirmation,
  field error association, modal labels, status feedback.
- [ ] JS disabled: guest checkout, geography fallback, recovery, cancellation.

Remaining: actual Chrome measurements and interactions, assistive technology
manual checks; broader WCAG/performance Phase 9. Detailed keyboard address
creation/editing and field-error focus are not fully covered by the new
keyboard test. Step 94.7.6/94.8/Phase 7 not begun.

Exact current inventory:
 1. README.md
 2. apps/cart/services.py
 3. apps/cart/views.py
 4. apps/catalog/admin.py
 5. apps/catalog/queries.py
 6. apps/catalog/services.py
 7. apps/catalog/views.py
 8. apps/orders/__init__.py
 9. apps/orders/admin.py
10. apps/orders/apps.py
11. apps/orders/dates.py
12. apps/orders/management/__init__.py
13. apps/orders/management/commands/__init__.py
14. apps/orders/management/commands/expire_orders.py
15. apps/orders/migrations/0001_initial.py
16. apps/orders/migrations/0002_history_protection.py
17. apps/orders/migrations/__init__.py
18. apps/orders/models.py
19. apps/orders/services.py
20. apps/orders/templatetags/__init__.py
21. apps/orders/templatetags/order_dates.py
22. apps/orders/urls.py
23. apps/orders/views.py
24. apps/shipping/admin.py
25. apps/shipping/migrations/0003_cityrate_provincerate.py
26. apps/shipping/models.py
27. apps/shipping/services.py
28. config/settings/base.py
29. config/urls.py
30. docs/architecture.md
31. docs/database-design.md
32. docs/decisions.md
33. docs/development-roadmap.md
34. docs/phase-6-design-specification.md
35. docs/phase-6-verification.md
36. docs/progress.md
37. docs/requirements.md
38. scripts/verification/fingerprint.py
39. static/storefront/shopping.css
40. templates/accounts/account_layout.html
41. templates/orders/checkout.html
42. templates/orders/detail.html
43. templates/orders/history.html
44. templates/shopping/cart.html
45. tests/browser/test_controlled.py
46. tests/test_orders.py

### Step 94.7.5.2 — keyboard accessibility and validation focus

Owner-local 94.7.5.1: 4 passed, 37 deselected in 9.86s; complete 41
passed in 57.76s, zero reported failures/skips. All 80 state/viewport
combinations completed: zero document overflow, RTL, layout/containment/
field/modal booleans true. Modal and grid booleans are vacuously true
where absent; font-family computed as Vazirmatn Variable, sans-serif,
not proof of resource loading. Eight dimensions and ten states as above.
94.7.5.1 accepted.

Django BoundField already emits aria-invalid and aria-describedby linking
the default error-list ID and help text; no duplicate ARIA added. Checkout
previously had no focus recovery on server-rendered errors. Mark invalid
checkout form in template, focus first enabled invalid field once at
initial page load through existing deferred feedback.js; no effect on
valid forms or no-JS validation. Bump existing asset query version.
Geography enhancement already keeps province focus and replaces city
options without moving focus; no geography code change.

New test_phase6_keyboard_address_create_edit uses Tab, arrows, Space,
Enter and keyboard text entry for creation/edit, native missing recipient,
server postal error, corrected values, default checkbox, province/city
refresh/focus, owned address persistence. Address model has one recipient
field, no title/optional address text. New
test_phase6_keyboard_profile_validation covers native missing names and
server whitespace rejection with linked Persian error and correction.
test_checkout_invalid_form_accessibility checks rendered Django semantics
for required name and postal errors. Existing functional geography and
ownership assertions retained. Actual keyboard execution pending.
Manual additions: verify invalid field focus and error announcement,
keyboard province/city change, address edit/save, and no-JS error recovery.
Actual screen-reader announcement test remains later manual acceptance.

Final PostgreSQL regression 242 passed in 16.16s; integration smoke 1
passed in 1.37s, 43 browser cases collected in 0.08s. Ruff lint/format,
Django check, migration consistency, npm consistency, Tailwind build,
JS syntax/static resolution, standalone Node 2 passed (60.17ms),
whitespace passed. Managed Chrome restriction not retried. Fingerprints
/tmp/gj94752-before and /tmp/gj94752-after match /tmp/gj946-before:
22 groups, media, 100 demo products, zero missing. No dependency/migration
changes or owner migrations. 48 candidates (23 tracked, 25 untracked),
two additional tracked paths: static/accounts/feedback.js, templates/base.html.
Index empty.

Owner-local sequential:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'phase6_keyboard_address_create_edit or phase6_keyboard_profile_validation'
    uv run --locked pytest -q -s tests/browser --browser chromium --browser-channel chrome --tb=short -k phase6_responsive_matrix
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
    uv run --locked pytest -vv tests/browser --browser chromium --browser-channel chrome --tb=long -k 'phase6_keyboard_address_create_edit or phase6_keyboard_profile_validation'
Focused 2, responsive 1, full 43. No 94.7.6/94.8/Phase 7 begun.

Exact current candidate inventory:
 1. README.md
 2. apps/cart/services.py
 3. apps/cart/views.py
 4. apps/catalog/admin.py
 5. apps/catalog/queries.py
 6. apps/catalog/services.py
 7. apps/catalog/views.py
 8. apps/orders/__init__.py
 9. apps/orders/admin.py
10. apps/orders/apps.py
11. apps/orders/dates.py
12. apps/orders/management/__init__.py
13. apps/orders/management/commands/__init__.py
14. apps/orders/management/commands/expire_orders.py
15. apps/orders/migrations/0001_initial.py
16. apps/orders/migrations/0002_history_protection.py
17. apps/orders/migrations/__init__.py
18. apps/orders/models.py
19. apps/orders/services.py
20. apps/orders/templatetags/__init__.py
21. apps/orders/templatetags/order_dates.py
22. apps/orders/urls.py
23. apps/orders/views.py
24. apps/shipping/admin.py
25. apps/shipping/migrations/0003_cityrate_provincerate.py
26. apps/shipping/models.py
27. apps/shipping/services.py
28. config/settings/base.py
29. config/urls.py
30. docs/architecture.md
31. docs/database-design.md
32. docs/decisions.md
33. docs/development-roadmap.md
34. docs/phase-6-design-specification.md
35. docs/phase-6-verification.md
36. docs/progress.md
37. docs/requirements.md
38. scripts/verification/fingerprint.py
39. static/accounts/feedback.js
40. static/storefront/shopping.css
41. templates/accounts/account_layout.html
42. templates/base.html
43. templates/orders/checkout.html
44. templates/orders/detail.html
45. templates/orders/history.html
46. templates/shopping/cart.html
47. tests/browser/test_controlled.py
48. tests/test_orders.py

### Step 94.7.5.4 — native select keyboard correction

Owner-local focused 94.7.5.2 run: one passed (profile validation), one
failed (address create/edit), 41 deselected in 4.49s. Province value was
empty after a single ArrowDown although focus assertion passed. Responsive
matrix and full 43-case rerun not executed by owner after that failure.
Favicon warning unrelated.

Source inspection: native Django select has empty placeholder and two
ordered fixture provinces; geography listener reacts only to committed
change and asynchronously populates city choices. Single ArrowDown followed
by immediate value read assumes platform-specific closed-select behavior.
Actual macOS popup/commit state not observed in managed environment.
Test now uses Space to open native select, Home to anchor, ArrowDown
through enabled options derived from DOM, Enter to commit, and Playwright
value/focus expectations. Applies to province/city during both creation
and editing; explicitly waits for matching city option and enabled state,
checks obsolete city removal. No programmatic value mutation, synthetic
change, forced interaction or sleep. All other workflow assertions and
passing profile test preserved. No evidence warrants application change.

Ruff lint/format (116 files), Git whitespace and browser collection
43 in 0.07s passed. Fresh /tmp/gj94754-after matches original
/tmp/gj946-before and /tmp/gj94752-final-fingerprint byte-for-byte:
22 groups, media, 100 demo products, zero missing. 48 candidates unchanged
(23 tracked, 25 untracked), index empty; same exact numbered inventory
above. Only tests/browser/test_controlled.py and this report modified.
No dependency/migration changes or owner migrations applied. Historical
242 PostgreSQL result retained, no application change requiring rerun.
Managed Chrome restriction not retried; native popup sequence still
requires owner-local verification.

Owner-local sequential:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'phase6_keyboard_address_create_edit or phase6_keyboard_profile_validation'
    uv run --locked pytest -q -s tests/browser --browser chromium --browser-channel chrome --tb=short -k phase6_responsive_matrix
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
    uv run --locked pytest -vv -s tests/browser --browser chromium --browser-channel chrome --tb=long --headed -k phase6_keyboard_address_create_edit
Expected selections 2, 1 (80 measurements), 43 respectively. Headed
diagnostic allows observing native popup and commit; no timeout increases.
No subsequent phase begun.

### Step 94.7.5.7 — native select observation only

Owner-local corrected focused run: 1 passed, 1 failed, 41 deselected
in 9.31s. Headed Chrome: 1 failed, 42 deselected in 8.34s. macOS,
Python 3.14.7, Django 5.2.19, pytest 9.2.0, pytest-playwright 0.10.0.
Chrome and isolated PostgreSQL setup/cleanup succeeded. Province helper
expected 1, actual empty; label and focus checks passed. Accessibility
snapshot showed empty placeholder selected and both fixture options.
Playwright reported navigation to /checkout/address/new/; method unknown.

The checkout address form is an ordinary POST form with native selects.
Geography JS listens to committed change and fetches cities, not key events
or navigation. Feedback focus enhancement does not select values; storefront
keyboard handler concerns Escape, and submit guards do not initiate address
submission. Enter causing implicit submission is plausible, not established.
Native popup automation behavior remains uncertain; no application defect
confirmed. No new keyboard sequence introduced.

Temporary _native_select_diagnostic in tests/browser/test_controlled.py
observes the unchanged Space/Home/ArrowDown/Enter sequence. NATIVE_SELECT
JSON lines capture before/after state, option metadata, target events,
defaultPrevented at capture and after dispatch, submit/invalid events,
request method/path, geography requests, frame navigation, document time
origin and original element connectivity. Test-side console/request/frame
listeners survive navigation; no bodies, credentials, OTPs or cookies logged.
Listeners are cleaned up; original value/focus assertions retained. No
minimal standalone comparison yet; real failure trace is first priority.
Remove instrumentation after diagnosis. No change to acceptance methodology.

Ruff lint/format (116 files), collection (43), whitespace passed.
Fresh /tmp/gj94757-after matches /tmp/gj946-before and /tmp/gj94754-after
byte-for-byte: 22 groups, media, 100 demo products, zero missing.
48 candidates unchanged, exact prior numbered inventory retained, index
empty. No application, dependency or migration changes. Historical 242
PostgreSQL result retained. Managed Chrome restriction not retried.

Owner-local diagnostic:
    uv run --locked pytest -vv -s tests/browser --browser chromium --browser-channel chrome --tb=long --headed -k phase6_keyboard_address_create_edit
Return NATIVE_SELECT lines and assertion result. POST plus submit indicates
submission; invalid events indicate native constraint rejection; input/change
and city GET indicate committed selection; changed document time origin
indicates replacement. Absent DOM events do not alone prove an OS popup
failure. Stop pending evidence; no final regression or subsequent phase.

### Step 94.7.5.9 — implicit submission correction; native select comparison pending

Owner headed diagnostic: 1 failed, 42 deselected in 8.31s; isolated
PostgreSQL setup and teardown succeeded. Focus, visible focus and accessible
label passed. Placeholder index 0 remained selected throughout Space, Home
and ArrowDown, with no input/change or geography request, no prevented
keyboard events and connected original element. Enter emitted submit with
submitter refresh_cities, method post, path /checkout/address/new/, followed
by navigation POST and replacement document (BODY focused, value empty).
This establishes implicit submission, not the cause of uncommitted selection.

Both address templates previously placed an enabled, hidden formnovalidate
refresh_cities submitter before Save. The default submitter is determined
by DOM order, not visibility. Save now precedes a single explicit refresh
submitter, visible/enabled by default for no-JS or failed initialization.
Geography enhancement hides and disables the fallback after initialization,
and reenables/reveals it after retrieval failure. No global Enter interception.
The native controls and original keyboard selection sequence/assertions
remain unchanged. Checkout and account creation/edit reuse the same forms.
Existing account SSR fallback test now asserts the new markup/order.
Existing enhanced and no-JS checkout browser cases additionally exercise Enter
on an empty required field and valid postal field (native block and successful
Save respectively); existing explicit no-JS refresh retained. These browser
assertions are collected, not executed. Temporary application event logging
removed after capturing the owner evidence.

Temporary standalone scripts/verification/native_select_probe.py uses headed
Chrome, a minimal required select with empty placeholder and two enabled
options and an ordinary form. Logs values/index/focus and key/input/change/
invalid/submit events per key; only its isolated form prevents submission
navigation. No application JS or database. Run from repository:
    uv run --locked python scripts/verification/native_select_probe.py
Return printed JSON. Same failure supports an environment-specific automation
limitation, but does not prove physical keyboard failure. A committed value
supports further evidence-based investigation of differences. No speculative
new sequence or acceptance-methodology adjustment. If comparison reproduces
the failure, propose automated focus/labels/native validation plus clearly
programmatic select_option for geography functionality, with explicit manual
physical-keyboard create/edit geography verification; owner approval required
before changing the failing scenario. Remove temporary probe after diagnosis.

Fresh PostgreSQL regression initially 241 passed, 1 failed (obsolete noscript
markup assertion in test_postal_code_create_edit_and_city_fallback); updated
assertion for the single shared fallback. Final 242 passed in 16.04s.
Driver/ORM smoke 1 passed, 42 deselected in 1.41s; collection 43 in 0.02s.
Ruff lint and format (117 files), Django check, makemigrations check, JS
syntax, standalone JS 2 passed (57.66ms), Tailwind build and static resolution,
Git whitespace passed. Managed Chrome not retried. No final browser
regression; existing 41-case acceptance and 80 responsive measurements are
historical. No dependency changes or migrations applied.
Fresh /tmp/gj94759-before and /tmp/gj94759-final match /tmp/gj946-before
and /tmp/gj94757-after byte-for-byte (22 groups, media, 100 demo products,
zero missing). No owner data or media changes.

Current complete candidate inventory (not staged), 26 tracked and 26
untracked, 52 total. Four additions relative to 48: geography.js,
accounts/form.html, test_customer_accounts.py and temporary native select
probe; no removals. Index empty; main, 4a3c9c8.

1. README.md
2. apps/cart/services.py
3. apps/cart/views.py
4. apps/catalog/admin.py
5. apps/catalog/queries.py
6. apps/catalog/services.py
7. apps/catalog/views.py
8. apps/shipping/admin.py
9. apps/shipping/models.py
10. config/settings/base.py
11. config/urls.py
12. docs/architecture.md
13. docs/database-design.md
14. docs/decisions.md
15. docs/development-roadmap.md
16. docs/progress.md
17. docs/requirements.md
18. static/accounts/feedback.js
19. static/accounts/geography.js
20. static/storefront/shopping.css
21. templates/accounts/account_layout.html
22. templates/accounts/form.html
23. templates/base.html
24. templates/shopping/cart.html
25. tests/browser/test_controlled.py
26. tests/test_customer_accounts.py
27. apps/orders/__init__.py
28. apps/orders/admin.py
29. apps/orders/apps.py
30. apps/orders/dates.py
31. apps/orders/management/__init__.py
32. apps/orders/management/commands/__init__.py
33. apps/orders/management/commands/expire_orders.py
34. apps/orders/migrations/0001_initial.py
35. apps/orders/migrations/0002_history_protection.py
36. apps/orders/migrations/__init__.py
37. apps/orders/models.py
38. apps/orders/services.py
39. apps/orders/templatetags/__init__.py
40. apps/orders/templatetags/order_dates.py
41. apps/orders/urls.py
42. apps/orders/views.py
43. apps/shipping/migrations/0003_cityrate_provincerate.py
44. apps/shipping/services.py
45. docs/phase-6-design-specification.md
46. docs/phase-6-verification.md
47. scripts/verification/fingerprint.py
48. scripts/verification/native_select_probe.py
49. templates/orders/checkout.html
50. templates/orders/detail.html
51. templates/orders/history.html
52. tests/test_orders.py

### Step 94.7.5.11 — approved combined native-select verification

Owner-local isolated headed Chrome probe (no application or database):
initial, Space, Home, ArrowDown and Enter all displayed empty value,
index 0, active province. All keyboard events were not prevented.
No input/change; Enter produced native invalid, not submission. This
reproduces the uncommitted selection independently of Green Jewelry.
The earlier application POST through refresh_cities was a separate
confirmed defect corrected in 94.7.5.9. The evidence strongly supports
an environment-specific limitation of this tested automated sequence,
not impossibility of all native-select automation or physical keyboard
failure. Physical verification remains pending.

Owner explicitly approved hybrid methodology. Renamed existing case to
test_phase6_keyboard_address_create_edit_functional_geography. The helper
_select_fixture_option_after_keyboard_focus checks focus reached by keyboard,
label association, visible focus, enabled control and exact enabled option,
then uses select_option programmatically and checks exact value and focus.
Creation and editing verify refreshed options, obsolete choices absent,
empty incompatible city, valid city selection, retained inputs, postal
validation and error focus, checkbox and save via keyboard, owned persistence
and checkout return. Profile validation unchanged. No synthetic events,
forced interactions, new keyboard sequence, skip or xfail. Existing enhanced
geography case now injects one controlled HTTP 503 and checks failure feedback,
visible/enabled fallback, disabled city, explicit fallback POST returning 200,
preserved fields and restored city choices, then normal dependent refresh
and implicit Save. Existing no-JS case retains explicit refresh and implicit
Save. Application correction unchanged. Temporary probe and obsolete helper
removed; historical evidence above retained.

#### Mandatory physical-keyboard acceptance (pending)

Prerequisites: owner-local functional Chrome, isolated fictional customer,
cart and two eligible provinces with cities, no real customer data. Use
a disposable acceptance database/environment with the approved schema,
never apply migrations to owner development as part of this step.
Start authenticated checkout with an existing fictional address. Use a
physical keyboard, no mouse during these checks. Record platform/browser,
date and actual result; any failure remains an unresolved accessibility
issue. Each unchecked field is pending, not a pass.

| # | Action | Expected result | Pass/fail |
|---|---|---|---|
| 1 | Navigate to new address | Form opens | ___ |
| 2 | Tab to province | Province focused | ___ |
| 3 | Inspect label/focus | Label and visible focus clear | ___ |
| 4 | Open native province with platform keyboard | Choices accessible | ___ |
| 5 | Navigate and commit province | Valid nonempty choice | ___ |
| 6 | Observe city refresh | Matching choices appear | ___ |
| 7 | Observe focus | No unexpected loss | ___ |
| 8 | Tab to city | City focused | ___ |
| 9 | Open city with keyboard | Choices accessible | ___ |
| 10 | Commit city | Valid nonempty choice | ___ |
| 11 | Complete required fields | Entries accepted | ___ |
| 12 | Activate primary Save by keyboard | Valid form submits | ___ |
| 13 | Check checkout | New address displayed | ___ |
| 14 | Tab to edit link and activate | Owned address opens | ___ |
| 15 | Inspect existing values | Previous values intact | ___ |
| 16 | Change province by keyboard | New province committed | ___ |
| 17 | Inspect city selection | Incompatible city cleared | ___ |
| 18 | Observe new choices | New province cities available | ___ |
| 19 | Commit valid city by keyboard | Correct city selected | ___ |
| 20 | Activate Save by keyboard | Edit submitted | ___ |
| 21 | Reopen saved address | Correct update persisted | ___ |
| 22 | Observe all option selections | No unexpected refresh submission | ___ |
| 23 | Observe navigation/focus | No unexpected navigation or focus loss | ___ |
| 24 | Submit with required field empty | Native validation blocks Save | ___ |
| 25 | Correct and activate Save | Correct primary submission | ___ |

Run sequentially from repo root; stop on any failure:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'phase6_keyboard_address_create_edit_functional_geography or phase6_keyboard_profile_validation or checkout_address_create_edit_and_geography or phase6_no_js_guest_address_recovery'
    uv run --locked pytest -q -s tests/browser --browser chromium --browser-channel chrome --tb=short -k phase6_responsive_matrix
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
Expected 4/39, 1/42 (80 measurements), 43 passed respectively; not executed.

Fresh checks: Ruff lint and format (116 files) passed; full browser
collection 43 (0.07s), focused collection 4/43 (39 deselected, 0.07s),
Django check zero issues, makemigrations no changes, Git whitespace clean.
First uv edit invocation failed creating default cache temp file (EPERM);
retried successfully with UV_CACHE_DIR=/tmp/gj5-uv. No app source changes
this step, so previous 242 regression, 2 JS and 1 smoke results retained
as historical; no managed browser launch or final browser execution.
Fresh /tmp/gj947511-before and /tmp/gj947511-final match /tmp/gj946-before
and /tmp/gj94759-final byte-for-byte. All 22 groups, media, 100 demo
products and zero missing preserved. No new dependencies or migrations.
51 candidates (26 tracked, 25 untracked); temporary probe removed,
no new candidate. Index empty, main, 4a3c9c8. Complete inventory:

1. README.md
2. apps/cart/services.py
3. apps/cart/views.py
4. apps/catalog/admin.py
5. apps/catalog/queries.py
6. apps/catalog/services.py
7. apps/catalog/views.py
8. apps/shipping/admin.py
9. apps/shipping/models.py
10. config/settings/base.py
11. config/urls.py
12. docs/architecture.md
13. docs/database-design.md
14. docs/decisions.md
15. docs/development-roadmap.md
16. docs/progress.md
17. docs/requirements.md
18. static/accounts/feedback.js
19. static/accounts/geography.js
20. static/storefront/shopping.css
21. templates/accounts/account_layout.html
22. templates/accounts/form.html
23. templates/base.html
24. templates/shopping/cart.html
25. tests/browser/test_controlled.py
26. tests/test_customer_accounts.py
27. apps/orders/__init__.py
28. apps/orders/admin.py
29. apps/orders/apps.py
30. apps/orders/dates.py
31. apps/orders/management/__init__.py
32. apps/orders/management/commands/__init__.py
33. apps/orders/management/commands/expire_orders.py
34. apps/orders/migrations/0001_initial.py
35. apps/orders/migrations/0002_history_protection.py
36. apps/orders/migrations/__init__.py
37. apps/orders/models.py
38. apps/orders/services.py
39. apps/orders/templatetags/__init__.py
40. apps/orders/templatetags/order_dates.py
41. apps/orders/urls.py
42. apps/orders/views.py
43. apps/shipping/migrations/0003_cityrate_provincerate.py
44. apps/shipping/services.py
45. docs/phase-6-design-specification.md
46. docs/phase-6-verification.md
47. scripts/verification/fingerprint.py
48. templates/orders/checkout.html
49. templates/orders/detail.html
50. templates/orders/history.html
51. tests/test_orders.py

## Step 94.7.6 — final verification before technical review

Repository main 4a3c9c8, empty index, 26 modified tracked + 25 untracked
nonignored = 51 candidates, same numbered inventory immediately above.
No source changes in this step. Earlier checkpoints are historical.

Owner-local Step 94.7.5.12: focused combined accessibility/geography
4 passed, 39 deselected (8.69s); responsive 1 passed, 42 deselected
(3.83s); complete Chrome 43 passed (61.24s), no failures. All 80
measurements (profile, address, address-new, address-edit, shipping,
review, confirmation, history, detail, dialog × 320x640, 375x812,
390x844, 768x1024, 1024x768, 1280x800, 1440x900, 1920x1080):
overflow 0, rtl rtl, layout/contained/fields/modal true, computed font
Vazirmatn Variable, sans-serif. Helper defaults for absent elements
are not measurements of those elements; computed font is not proof of
font-file loading. Favicon 404 nonblocking. Automated 94.7.5 closed;
physical keyboard 0/25 and actual screen-reader checks pending Step 95.

Fresh managed commands (uv run --locked --no-sync, existing cache
UV_CACHE_DIR=/tmp/gj5-uv), sequential isolated PostgreSQL pytest-django
runs with migrations enabled, no owner DB migration:
- pytest -q tests --ignore=tests/browser: 242 collected/passed, 15.53s.
- same with -k concurrent: 32 passed, 210 deselected, 3.23s.
- pytest -q tests/test_orders.py: 68 passed, 6.01s.
- same with -k history_migration_reverse_reapply: 1 passed, 67 deselected, 0.53s.
- pytest -q tests/browser -k live_server_orm: 1 passed, 42 deselected, 1.48s.
No failures, errors or reported skips. All subsets overlap; do not add.
Concurrency collection: catalog SKU 1, admin SKU 1, accounts 4
(OTP consumption/account provisioning/rate limits/default address),
orders 15 (last unit, duplicate, shipping update/removal, cancel/expire,
overlap, reduction, quantities, repeated expire, cart mutation, cross-account
token), shopping 11 (additions, update/remove/clear/merge/favorite/
unfavorite/save/restore/move). ThreadPoolExecutor workers use independent
Django thread connections and close/clean connections.
History migration audit: public function and four triggers removed/reinstalled,
unrelated public table/index names, constraints, ordinary functions and
noninternal trigger definitions unchanged; existing order/variant survived;
snapshot update refused and legitimate cancellation passed. Not exhaustive
internal catalog or privileged/TRUNCATE protection.
Development migration plan (read only): orders.0001, orders.0002, shipping.0003.
Additive tables/constraints/index and reversible trigger SQL; no owner migration.
Ruff lint/format 116 files, uv lock --check --offline, npm ls --depth=0,
npm run build, node --test tests/otp-coordination.test.cjs (2, 61.203ms),
first-party JS node --check, Django check and makemigrations --check --dry-run,
findstatic geography/feedback/store.css, temporary collectstatic (153 files),
docker compose config --quiet, git diff --check, load_demo_catalog --dry-run
(100 existing, 0 would create/skipped/conflicts) passed. npm http-proxy
deprecation warning nonblocking. Browser collection 43 in 0.02s; managed
Chrome SIGABRT/EPERM not retried. No independent managed browser interaction.

### Requirements-to-evidence matrix (Step 93 and corrections)

Evidence key: O = tests/test_orders.py (68 fresh pass); B =
tests/browser/test_controlled.py (43 owner-local pass); A =
tests/test_customer_accounts.py and S = tests/test_shopping.py (included
in 242 fresh pass). Test names below omit test_ prefix. All rows mean
automated evidence passed, owner acceptance pending; where evidence is
source inspection or representative coverage, it is explicitly identified.
Manual group numbers refer to the checklist below. No row implies WCAG
certification or full manual acceptance.

| ID | Requirements | Implementation | Evidence (test names or source) | Manual group / limitation |
|---|---|---|---|---|
| C1 | Guest cart preservation, login required, merge | cart/services.py, orders/views.py, accounts | B checkout_guest_authentication_and_profile, S concurrent_shopping_operations[merge] | 1 |
| C2 | Required names, verified mobile, optional email, reuse | orders/views.py, accounts/forms.py, checkout.html | B checkout_guest_authentication_and_profile, phase6_keyboard_profile_validation; O checkout_progression_and_reconfirmation | 2 |
| C3 | Progression, backward navigation, direct-step restriction, Persian errors | orders/views.py, checkout.html | O checkout_progression_and_reconfirmation, cross_account_quote_and_bad_progression, checkout_invalid_form_accessibility; B checkout_guest_authentication_and_profile | 2, 5 |
| A1 | Existing/default address, create/edit, ownership | accounts/forms.py, accounts/address services, orders/views.py | B checkout_address_create_edit_and_geography; A profile_address_ownership_defaults_and_normalization, concurrent_default_address_updates | 3 |
| A2 | Dependent provinces and cities, Persian/Arabic digits, postal validation and leading zero | accounts/forms.py, geography.js | A postal_code_normalization, invalid_postal_codes, postal_code_create_edit_and_city_fallback; B checkout_address_create_edit_and_geography | 3 |
| A3 | Enhanced geography, HTTP 503 recovery, no-JS fallback, implicit Save and required validation | geography.js, both address templates | B checkout_address_create_edit_and_geography, phase6_no_js_guest_address_recovery; A postal_code_create_edit_and_city_fallback | 3, 17 |
| A4 | Accessible labels and focus, physical native selection | form_fields.html, feedback.js | B phase6_keyboard_address_create_edit_functional_geography; O checkout_invalid_form_accessibility | 15, 16; actual native keyboard commitment pending |
| S1 | Province rate, city override, free threshold, disabled/missing destination | shipping/services.py, shipping/models.py | O shipping, concurrent_shipping_change/removal; B checkout_shipping_review | 4; real rates not approved |
| S2 | Integer Toman, correct totals, historical shipping snapshot | orders/services.py, models.py, checkout.html | O shipping, snapshot_guard, quote_changes; B checkout_shipping_review, order_admin_lifecycle_and_snapshots | 4, 5, 13 |
| O1 | Durable quote, stale rejection, explicit reconfirmation | orders/services.py, views.py | O quote_changes, remaining_quote_changes, stale_quote_and_expiry, checkout_progression_and_reconfirmation; B checkout_stale_quote_reconfirmation | 6 |
| O2 | Atomic creation, stable reference, idempotent duplicate/retry, cross-customer isolation | orders/services.py, models.py | O order_replay_and_cancel, order_rollback, multiline_rollback_retry, concurrent_duplicate_confirmation, concurrent_cross_account_token, token_identity_validation_and_collision; B order_lifecycle_duplicate_and_lost_response | 7, 8 |
| O3 | Response loss, cart conversion, wishlist/saved preservation | orders/views.py, services.py, cart/services.py | O checkout_review_navigation_recovers_committed_order, multiline_rollback_retry; B order_customer_navigation_recovery, order_lifecycle_duplicate_and_lost_response | 8; native reload/bfcache not separately certified |
| O4 | Immutable items, customer/delivery and financial snapshots | orders/models.py, migrations/0002_history_protection.py | O snapshot_guard, paid_lifecycle_and_history_delete, history_migration_reverse_reapply; B order_admin_lifecycle_and_snapshots | 7, 9, 11; privileged operations outside guard |
| O5 | Reservations, available stock, concurrent stock protection | orders/services.py, catalog/services.py, queries.py | O concurrent_last_unit, concurrent_multiple_quantities, concurrent_stock_reduction, concurrent_overlapping_orders, concurrent_cart_mutation_order, admin_permissions_and_inventory | 12 |
| O6 | Cancellation, expiration, release | orders/services.py, management/commands/expire_orders.py | O order_replay_and_cancel, stale_quote_and_expiry, concurrent_cancel_expire, concurrent_expiration_repeated; B order_lifecycle_history_cancellation_and_expiration | 10 |
| U1 | Pending confirmation, history/detail, pagination, ownership, commercial/status presentation, eligible cancellation | orders/views.py, templates/orders | O checkout_http, order_ownership_and_csrf; B order_lifecycle_history_cancellation_and_expiration (customer pagination implemented via Paginator; representative browser coverage) | 7, 9, 10 |
| U2 | Review navigation recovery, no premature payment | orders/views.py, checkout.html | O checkout_review_navigation_recovers_committed_order; B order_customer_navigation_recovery; source inspection no payment provider | 8; Phase 7 |
| D1 | Persian admin search/filter/page, read-only history, notes/tracking/history | orders/admin.py, models.py | O order_admin_presentation, admin_order_pagination; B order_admin_lifecycle_and_snapshots | 11 |
| D2 | Permissions, paid-only fulfillment, reservation states | orders/admin.py, services.py | O paid_lifecycle_and_history_delete, admin_permissions_and_inventory, admin_expired_reservation_rendering; B order_admin_browser_permissions | 11; paid fixture only |
| D3 | Physical/reserved/available, invalid reductions, expired unreconciled | catalog/admin.py, queries.py, services.py | O admin_permissions_and_inventory, admin_expired_reservation_rendering, concurrent_stock_reduction | 12 |
| L1 | RTL, Persian digits, Toman, Tehran, Jalali | orders/dates.py, templatetags/order_dates.py, templates | O jalali_boundary, jalali_reference_dates, jalali_full_range_against_icu; B phase6_responsive_matrix | 13; 2000–2100 daily ICU comparison, not astronomical certification |
| L2 | Responsive checkout/history/detail/dialog | shopping.css, checkout/detail/history templates | B phase6_responsive_matrix 80/80 | 14; applicable assertions only; computed font not loading proof |
| L3 | Keyboard navigation, focus, error association/first invalid, reduced motion | feedback.js, form_fields.html, CSS | O checkout_invalid_form_accessibility; B phase6_keyboard_profile_validation, phase6_keyboard_address_create_edit_functional_geography, phase6_keyboard_reduced_motion | 15,16; physical/native and screen reader pending |
| L4 | Single matching assertive error, no-JS | orders/views.py, feedback.js, templates | B phase6_single_checkout_alert, checkout_no_js, phase6_no_js_guest_address_recovery | 16,17; actual announcements pending |
| I1 | CSRF, ownership, staff permission, session separation, replay isolation | orders/views.py, services.py, admin.py, accounts | O order_ownership_and_csrf, checkout_security_remaining, cross_account_quote_and_bad_progression, concurrent_cross_account_token; A staff_password_and_otp_sessions_coexist; B order_admin_browser_permissions | 1,9,11 |
| I2 | Token protection, deterministic locking, rollback, history protection | orders/services.py, migrations/0002_history_protection.py, shipping/services.py | O token_identity_validation_and_collision, concurrent_overlapping_orders, order_rollback, multiline_rollback_retry, history_migration_reverse_reapply | 6–12; privileged DB operations excluded |
| I3 | Server-authoritative money, no live provider | orders/services.py, views.py | O checkout_security_remaining, quote_changes, shipping; source inspection of confirmation | 5,7; payment deferred |

### Prepared Step 94.9 procedure — DO NOT EXECUTE in Step 94.7.6

From repository root, after separate approval, confirm main/HEAD/index and
review the approved candidate inventory, check Docker Compose db health and
Django development database identity (no password output).
Commands below are preparation only. Stop on any mismatch or error.

```sh
git rev-parse --show-toplevel
git branch --show-current
git rev-parse --short HEAD
git status --short
docker compose ps db
uv run --locked python manage.py shell --settings=config.settings.development -c 'from django.db import connection; print({k:connection.settings_dict[k] for k in ("ENGINE","NAME","HOST","PORT")}); c=connection.cursor(); c.execute("SELECT current_database(), current_user"); print(c.fetchone()); c.close()'
docker compose exec -T db sh -c 'psql -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Atc "SELECT current_database(), current_user"'
```

Confirm same intended development database and expected local port/container.
Quiesce development server and other writers; use private external directory
and unique timestamp, never overwrite an earlier backup. Ensure sufficient
space and secure permissions. Keep DB dump and separate private uploaded media
backup outside Git; hash both, and verify readable backup catalog. A dump
contains sensitive data, unlike fingerprints. Do not share it.

```sh
umask 077
backup=$(mktemp -d "$HOME/green-jewelry-backup-XXXXXX")
docker compose exec -T db sh -c 'pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$backup/development.dump"
test -s "$backup/development.dump"
docker compose exec -T db pg_restore --list < "$backup/development.dump" > "$backup/dump-list.txt"
test -s "$backup/dump-list.txt"
shasum -a 256 "$backup/development.dump" > "$backup/dump.sha256"
shasum -a 256 -c "$backup/dump.sha256"
uv run --locked python manage.py shell --settings=config.settings.development -c 'import json; from scripts.verification.fingerprint import fingerprint; print(json.dumps(fingerprint(),sort_keys=True,indent=2))' > "$backup/before.json"
uv run --locked python manage.py migrate --plan --settings=config.settings.development
```

Require successful status of each command; catalog listing is not proof of
restorability. Review only orders.0001, orders.0002 and shipping.0003; any
additional migration or fingerprint difference blocks execution. If authorized
in Step 94.9 only, run:

```sh
uv run --locked python manage.py migrate --settings=config.settings.development
uv run --locked python manage.py showmigrations orders shipping --settings=config.settings.development
uv run --locked python manage.py migrate --plan --settings=config.settings.development
uv run --locked python manage.py check --settings=config.settings.development
uv run --locked python manage.py shell --settings=config.settings.development -c 'import json; from scripts.verification.fingerprint import fingerprint; print(json.dumps(fingerprint(),sort_keys=True,indent=2))' > "$backup/after.json"
cmp "$backup/before.json" "$backup/after.json"
uv run --locked python manage.py load_demo_catalog --dry-run --settings=config.settings.development
uv run --locked python manage.py runserver --settings=config.settings.development
```

Compare JSON payloads if informational import count differs; require all
22 group hashes, media hash and 100 demo/zero missing unchanged. Inspect
new tables and public.gj_protect_order_history() / four triggers using
read-only PostgreSQL catalog queries; confirm existing schema and data.
Expect no pending migrations and demo dry-run 100 existing. Browse storefront
read-only; do not create owner orders/rates as smoke. On failure stop writers,
preserve backup, logs and migration state, report exact error, assess actual
transaction state; no automatic reversal, reset or restore. Restore or a
restore rehearsal requires separate explicit authorization.

### Prepared Step 95 acceptance (do not execute yet)

Use an isolated disposable PostgreSQL database and separate MEDIA_ROOT;
configure explicit database name distinct from owner DB and test DB, verify
current_database() before any write. With later approval migrate that database,
create fictional users and staff (view-only/change/no permission), two
provinces/cities, test rates (province 50, city 30, threshold 200),
fictional simple and variable products (stock 5, integer price 100), one
discount, existing/default address, wishlist/saved item and guest cart.
Use console OTP only in development, never actual SMS/payment. Existing
tests/test_orders.py setup_customer and tests/browser/test_controlled.py
_checkout_seed/_lifecycle_seed demonstrate fixtures, not scripts to run
against owner DB. For paid-state administration use an isolated test-only
fixture (not payment override); expiration via controlled fixture timestamp
and expire_orders, dry-run first. Keep original demo catalog untouched;
use separate fictional inventory, no owner uploads or actual customer data.
All checks below pending. Record browser, date, pass/fail and notes for
each; stop on defects. Keyboard checklist above (25 items) is incorporated
as group 15 and must have individual results.

| # | Preconditions / route | Action | Expected UI and data/inventory | Pass/fail | Notes |
|---|---|---|---|---|---|
| 1 | Anonymous, product/cart | Add two, checkout, OTP sign in | Guest cart merges, intended checkout, no duplicate lines | ___ | ___ |
| 2 | Incomplete customer, checkout/profile | Submit blank names then valid names, omit email; revisit | Persian errors; verified mobile reused, names persist, no extra required fields | ___ | ___ |
| 3 | Checkout/address, two owned addresses | Select default, add/edit, change province/city, invalid then zero-leading Persian postal code | Correct owned address saved, no foreign address access | ___ | ___ |
| 4 | Shipping with test rates | Compare province, override, threshold; disable destination and remove rate | Correct Toman fee; blocked unavailable/missing | ___ | ___ |
| 5 | Review with discount | Check items, quantity, discount, address and totals, navigate back | Correct server totals; no order before confirm | ___ | ___ |
| 6 | Reviewed quote, second admin/customer session | Change test price/quantity/rate/address; confirm | Persian stale notice, cart retained, no reservation; review and explicitly reconfirm | ___ | ___ |
| 7 | Valid review | Confirm once | Stable reference, unpaid status, snapshot totals, reservations, converted cart removed only | ___ | ___ |
| 8 | Controlled response-loss fixture | Repeated confirmation/review using UI; if response lost return to review or order history and open original | One order, same reference, one reservation set; no hidden URL/token needed | ___ | ___ |
| 9 | Account orders, several fixtures | Browse history/detail/pages, compare old snapshots after current catalog changes, attempt foreign detail | Correct ordering/status/Jalali, historical data intact, foreign excluded/rejected | ___ | ___ |
| 10 | Eligible unpaid, expired fixture | Dismiss then confirm cancel; repeat; dry-run and reconcile expiration in disposable DB | Persian feedback, release once, no cart restoration, no payment | ___ | ___ |
| 11 | Admin staff/view-only/paid test fixture | Search Persian reference/mobile, filter/page, inspect snapshots, edit notes/tracking; try unpaid and valid paid sequential transitions | Readonly history, proper permissions, rejection feedback, status history, paid-only fulfillment | ___ | ___ |
| 12 | Admin inventory with active/expired/released fixture | Compare physical/reserved/available; attempt reduction below reserved | Correct counts, rejected invalid reduction; expired unreconciled labeled | ___ | ___ |
| 13 | All checkout/order/admin pages | Inspect RTL, digits, Toman, Jalali Tehran dates/statuses | Correct Persian presentation and readable identifiers | ___ | ___ |
| 14 | Mobile/tablet/desktop | Execute all 10 states at eight matrix widths, scroll and open cancel dialog | No overflow/obstruction, usable targets, readable form and totals | ___ | ___ |
| 15 | Physical keyboard, fictional address | Complete all 25 dedicated checks above without mouse | Native option commitment, refresh, focus and save verified | ___ | ___ |
| 16 | Screen reader + keyboard, reduced motion | Read labels/errors, trigger one stale error, inspect announcement count, dismiss/confirm modal | Meaningful single matching announcement, focus restored/visible, usable controls | ___ | ___ |
| 17 | Disable JS, guest checkout | OTP, profile, explicit refresh cities, address, review, confirm, history recovery/cancel | Essential SSR flow works, native validation, no duplicate order | ___ | ___ |
| 18 | Prior storefront routes | Browse/search/filter product, variant, cart update/remove, wish/save/restore, OTP/logout/admin session | Existing Phase 1–5 behavior preserved; data only in disposable fixture | ___ | ___ |

No actual manual acceptance performed. Screen-reader output depends on chosen
AT/browser and must be observed, not inferred from roles. Phase 9 broader
WCAG/performance audit remains separate.

### Final preservation and durable evidence plan

Fresh /tmp/gj9476-before and /tmp/gj9476-final match recovered
/tmp/gj946-before and /tmp/gj947511-final byte-for-byte. 22 groups
(13 catalog, five shopping, four customer/address/geography), media
identical, 100 demonstration products and zero missing media.
SHA-256 of complete fingerprint file:
fd03cd1d740aac3d65e87a391171fca04ba7b2f7797bbe4ccfd43d34b091b203.
Older temporary files include partial/non-fingerprint outputs; don't
reconstruct them or claim original pre-Phase-6 values recovered.
Retain existing historical reports. Proposed owner-only external evidence
location: a new private directory under $HOME/green-jewelry-evidence-*.
Outside workspace write permission; not created here. Execute only with
owner-local permission, before temporary files disappear:

```sh
umask 077
evidence=$(mktemp -d "$HOME/green-jewelry-evidence-XXXXXX")
cp -p /tmp/gj946-before /tmp/gj947511-final /tmp/gj9476-before /tmp/gj9476-final "$evidence/"
(cd "$evidence" && shasum -a 256 gj946-before gj947511-final gj9476-before gj9476-final > SHA256SUMS && shasum -a 256 -c SHA256SUMS)
(cd "$evidence" && stat -f '%N %Sm' -t '%Y-%m-%d %H:%M:%S %z' gj946-before gj947511-final gj9476-before gj9476-final > capture-mtimes.txt)
date -u > "$evidence/archive-created-utc.txt"
```

Use preserved mtimes as available file capture metadata, not independently
authenticated timestamps. Keep copies of additional valid historical
fingerprints if available, never overwrite original evidence. Hashes/counts
only; no credentials or raw customer records. Retain securely and use
for later pre/post migration comparison.

Final candidate scan: 51 paths, 26 tracked and 25 untracked, no deleted
tracked paths, no changed lockfiles/dependency declarations, no candidate
environment files, dumps, media, screenshots, traces, dependency directories
or temporary native probe. Targeted private-key and common token signature
scan reported no matching candidate paths; not exhaustive secret certification.
Historical limitations retained: managed Chrome restriction, tested owner Chrome
only, physical keyboard and actual AT pending, targeted not comprehensive
WCAG, Phase 9 broader auditing, favicon 404, native reload/bfcache not
independently certified, historical pre-Phase-6 evidence limitation,
privileged database operations outside ordinary guard, pending three
development migrations, Phase 7 payment, real rates/launch configuration
owner approval, previously accepted demonstration-image limitations.

Status: Phase 6 implementation and automated verification complete;
final technical review (94.8), owner-development migration (94.9) and
manual acceptance (95) pending. No phase advanced, nothing staged.

## Step 94.8 — final technical review (2026-12-06, Tehran)

Decision B: conditionally ready, operational prerequisites outstanding.
No application/test changes authorized or made. Main 4a3c9c8, empty index,
26 modified tracked + 25 untracked = 51 (exact inventory above unchanged);
no deleted tracked paths, dependency changes or temporary diagnostic files.

### Review evidence and findings

Source inspection covered the tracked changes and untracked orders models,
services, admin, views, migrations, templates, localization, shipping
service, fingerprint utility, tests and Phase 6 documentation.
Historical verification remains 242 PostgreSQL, 32 concurrency overlap,
68 order overlap, 1 reversal overlap, 43 owner Chrome, 2 standalone JS
(287 unique across principal suites), 80 measurements, 36,890 ICU date
comparisons. Do not present these as fresh executions.

- Architecture: SSR/forms/ORM, explicit service transactions, existing
  account/cart/catalog/shipping boundaries; local imports bridge catalog
  and orders availability instead of duplicating calculations. No new SPA,
  REST, business signals or dependencies. Dense one-line checkout templates
  are less readable but no scope-blocking redesign justified.
- Confirmation: orders/services.py review/digest/create_order verifies
  profile, owned address, eligible variant and shipping; recalculates
  integer amounts, hashes customer/address/line/rate data, locks customer,
  UUID advisory key, shipping tables SHARE, product and variant IDs ascending.
  Creates order/items/reservations/history and removes selected cart lines
  in one atomic transaction. Cart mutations and address services share
  customer lock. No external provider calls. Existing rollback injections
  cover intermediate writes, not low-level COMMIT failure.
- Idempotency: full UUID unique, owner/digest service checks, second lookup
  after advisory lock; views.checkout owner-scoped POST replay returns
  existing detail without digest revalidation because it makes no mutation.
  GET review matches session customer/token/digest and redirects only;
  ordinary history access is independent recovery. Native reload/bfcache
  not independently certified. 64-bit lock key collisions serialize unrelated
  tokens, full UUID uniqueness remains authoritative.
- Stock: orders/services reserved/available/with_reserved exclude expired
  rows; variant stock adjustment locks variant and refuses reduction below
  active holds. Cart eligibility, merge, restore, storefront filters,
  catalog cards and admin annotations share rules. Release locks order,
  updates active reservation state and history once; expiration reconciles
  unpaid pending orders; no payment consumption implemented. Concurrency
  tests substantiate specific tested races, not proof of every schedule.
- Money: effective_price retains discount start/end and scope rules; shipping
  city override takes precedence (including disabled), missing/disabled
  destinations reject, threshold uses net merchandise. DB money and line
  consistency checks, positive reservation quantity, unique order/variant,
  one reservation/item, PROTECT foreign keys. No browser amounts accepted.
- Security/admin: customer_required plus customer identity, scoped address
  and order lookups, POST cancellation, CSRF middleware/templates, no-store
  decorator, existing safe next/session separation. OrderAdmin readonly
  snapshot/status fields, save_model restricted notes/tracking; change-only
  actions and service permission checks, paid sequential matrix with tracking
  for shipping, no payment fabrication. Reservation admin readonly.
  Escaped snapshot rendering via format_html_join; targeted scan below not
  penetration test. No external SMS/payment added.
- Migration graph: orders.0001 depends accounts.0001/catalog.0004;
  orders.0002 depends orders.0001; shipping.0003 depends shipping.0002.
  Independent shipping branch may run after orders. Historical actual plan
  orders.0001, orders.0002, shipping.0003. Additive schema; trigger migration
  reversible. Historical test_history_migration_reverse_reapply verifies
  four triggers/function, unrelated public catalog names/definitions,
  preserved order/variant and allowed cancel. Privileged schema changes,
  TRUNCATE and direct lifecycle writes outside application guards.
- UI/accessibility: actual owner 43 Chrome, 80 responsive combinations,
  hybrid native select methodology accurately documented, 25 physical
  checks all pending; screen reader and Phase 9 WCAG/performance pending.
  No new evidence reopening tested native popup investigation.
- Queries: history uses Paginator(20); detail prefetch items; admin
  reservation EXISTS, inline select_related reservation/order/actor;
  catalog prefetch annotations, reservation composite index. Existing
  storefront 12-query budget historically passed. Cart/review issue below.
- Test quality: transactional fixtures and dedicated ORM worker, temporary
  media, controlled OTP/network interception, real request forwarding before
  discarded response, explicit persisted state, 503 recovery, no-JS,
  keyboard and measurement assertions. Counts overlap as specified.
  Responsive every() defaults not positive measurements of absent elements,
  font family not resource proof, no exhaustive schedule/commit-failure audit.

### Findings register

| ID/severity | Evidence, impact and verification | Mitigation / gate |
|---|---|---|
| R1 Medium operational | Fresh migrate --plan and fingerprint failed PostgreSQL 127.0.0.1:5432 Connection refused; docker compose ps db failed missing /Users/saman/.docker/run/docker.sock. makemigrations reports no model changes but DB history warning. Current DB state cannot be verified. | Owner restore existing Docker service availability; rerun read-only plan/fingerprint before migration. Blocks 94.9 until verified. |
| R2 Medium evidence retention | All four /tmp/gj946-before, gj947511-final, gj9476-before, gj9476-final absent (ls no such file). No $HOME/green-jewelry-evidence-* match. Historical SHA256 fd03cd1d740aac3d65e87a391171fca04ba7b2f7797bbe4ccfd43d34b091b203 recorded but bytes not recoverable from hash. | Owner check actual terminal/archive/backup; verify recovered bytes against checksum, archive outside repo. If unavailable, capture new report after DB restored and compare complete file digest to recorded hash, explicitly label new output (not original); owner acknowledge loss of original artifacts. Blocks preservation signoff until resolved/accepted. |
| R3 Medium operational | Prepared 94.9 command list relies on manual exit status checks; plain pg_dump redirection may leave partial nonempty file. No concrete media backup command or explicit comparison to archived baseline in command block. | Use individually gated commands (see below). Block migration until backup and precheck successful; no automatic restore. |
| R4 Medium acceptance preparation | Step 95 text names fixture helpers but no exact isolated settings/seed command; base.MEDIA_ROOT fixed to repo media, POSTGRES_DB environment configurable. Following generic runserver alone could use owner DB/media. | Prepare explicit separate settings and fixtures with unique separate DB/media and identity checks before Step 95. Does not block schema migration if R1–R3 resolved; blocks manual acceptance execution. |
| R5 Low performance | apps/cart/views.py lines() 18–35 fetches variants without with_reserved; available_quantity -> orders/services.available/reserved executes one extra aggregate per eligible row. review() 51–81 also per-line reads under confirmation locks. Cart line cap bounds work; saved list can grow. Source-level N+1, not measured latency. | Owner decide whether targeted annotation/query-budget correction now or Phase 9; no correctness defect shown; does not block 94.9. |
| R6 Informational coverage | Rollback tests inject failures in service, not low-level COMMIT; historical trigger/lock tests are bounded. | Preserve honest limits, no new features; no migration block. |
| R7 Informational | Native keyboard 0/25 and actual AT pending; historical browser scope Chrome only and favicon 404. | Mandatory Step 95 manual checks; no migration block. |

No critical/high application defect established. No source/test changes.
The review does not certify all possible concurrent schedules or security
threats. Existing commercial rates, payment integration and production
least-privilege configuration remain later approval boundaries.

### Operational procedure amendments (prepared only)

For R1, owner-local check Docker Desktop and existing db service; use
docker compose ps db and existing service startup if needed, then run
uv run --locked python manage.py migrate --plan --settings=config.settings.development.
Do not create/reset/restore another owner DB. Run fingerprint utility as
documented in 94.7.6; use NEW unique output, check exit code and JSON content.
Compare complete file SHA256 to recorded digest (including informational
banner if same format). Different digest cannot prove preservation; inspect
recovered baseline if available and stop on unexplained differences.
Check owner-local /tmp files separately; managed absence does not prove
owner terminal absence. Do not recreate historical bytes from hashes.
If originals found, use the earlier private archive procedure with
umask 077, cp -p, SHA256SUMS and capture metadata; verify the recorded
reference before copying. Outside-repo directory not created.

R3: execute only after later 94.9 approval and quiescence, with unique
private backup directory and sufficient space. Use explicit command guards:
```sh
docker compose exec -T db sh -c 'pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$backup/development.dump" || { echo "Dump failed; STOP"; return 1; }
```
Run in a shell function or script (return valid only in function/sourced
script); alternatively check status immediately and stop manually on
nonzero. Require nonempty dump, successful pg_restore --list, checksum and
pre-fingerprint comparison before any migrate. For media (quiesced writers)
use tar -C repository_root -cf "$backup/media.tar" media, check status,
tar -tf and SHA256; ensure directory is private, no raw media in Git.
Use actual repo root path, not literal repository_root. Archive readability
is not restoration proof. Any restoration requires separate authorization.

R4: acceptance setup remains preparation only. Before Step 95 create
separate owner-approved local settings importing development, override
DATABASES default NAME with unique disposable database and MEDIA_ROOT with
unique external temporary directory; assert both actual DB connection
identity and resolved media path before migrating/seeding. Never reuse
test_ database or owner database. Explicit later fixture procedure should
reuse _checkout_seed/_lifecycle_seed concepts with fictional products,
two provinces/cities/rates, OTP console and distinct permissions, plus
test-only paid fixture; browser helpers themselves require isolated pytest
fixtures, not direct owner DB execution. No acceptance records created.
All 18 groups and 25 keyboard checks remain intact.

### Fresh checks

Django check zero issues; makemigrations --check --dry-run no model
changes BUT database connection warning (history consistency unverified);
MigrationLoader(None) graph parents confirmed; actual current migrate plan
blocked. Ruff lint/format 116 files passed, uv lock --check --offline
passed, npm ls --depth=0 passed (http-proxy warning), Compose config
quiet passed, browser collection 43 in 0.02s, git diff --check clean.
No new DB tests because DB unavailable; historical results retained.
Fresh fingerprint blocked, no owner data operations. Partial failed
/tmp/gj948-review output is not a valid fingerprint or historical evidence.
Candidate scan only path names: no private-key/common token signatures,
environment files, dumps, media, screenshots/traces/dependency directories
or deleted paths. Not exhaustive security certification.

Decision: B conditional readiness. Resolve R1–R3 before Step 94.9; owner
decision on R5 and R2 evidence loss; R4 before Step 95. No backup, archive,
migration, manual acceptance, staging, commit, push, deploy or Phase 7.

## Step 94.8.3 — authorized cart query optimization (2026-12-06)

Owner-local 94.8.1/2: restarted existing PostgreSQL 17 container, accepting
connections, Django check zero issues and exactly three pending migrations.
Original temporary reports unavailable; newly captured matching report
archived outside repository at
/Users/saman/GreenJewelry-Verification/phase6-20261206-104354
(phase6-pre-migration.json and SHA256SUMS). This is new matching evidence,
not recovered originals. Managed archive read and checksum independently
verified; direct PostgreSQL available despite Docker API permission denied.
R1 and R2 resolved. R3 backup gates pending 94.9; R4 isolated manual
environment pending 94.11. R5 explicitly authorized, implemented and
PostgreSQL verified; browser acceptance pending, not closed.

Root cause: cart/views.py lines() retrieves unannotated variants, then
available_quantity -> orders.services.available -> reserved aggregate
per displayed row. page() invokes lines for both cart and saved rows;
HTMX redirects/GET share presentation. Existing discount prefetch was
bypassed by effective_price's ordered related query; values__attribute
was not loaded for labels. Smallest cart-local correction wraps actual
variant retrieval in with_reserved, prefetches values__attribute and
passes prefetched discounts to existing effective_price. No changes to
business rules, allocation, checkout locks, mutations, or frontend.

Actual CaptureQueriesContext around complete client GET cart response,
fixtures/login/cart preparation outside capture. 20 fictional variants,
each discounted 10% with active reservation, customer path includes equally
sized saved list. Guest prepared via real cart actions after initial
direct session fixture failed to populate; both successful measurements
used equivalent setup. Standalone reservation SQL identified by SELECT
SUM and FROM orders_inventoryreservation (not annotated SELECT).

| Cart | Variants | Before | After | Reservation before | After | Reduction |
|---|---:|---:|---:|---:|---:|---|
| Guest | 1 | 15 | 12 | 1 | 0 | 3 (20.0%) |
| Guest | 5 | 27 | 12 | 5 | 0 | 15 (55.6%) |
| Guest | 10 | 42 | 12 | 10 | 0 | 30 (71.4%) |
| Guest | 20 | 72 | 12 | 20 | 0 | 60 (83.3%) |
| Customer + saved | 1 | 29 | 23 | 2 | 0 | 6 (20.7%) |
| Customer + saved | 5 | 50 | 20 | 10 | 0 | 30 (60.0%) |
| Customer + saved | 10 | 80 | 20 | 20 | 0 | 60 (75.0%) |
| Customer + saved | 20 | 140 | 20 | 40 | 0 | 120 (85.7%) |

No measured latency claims. Three new permanent cases in existing
tests/test_shopping.py: test_cart_reservation_query_budget[guest/customer]
and test_cart_reservation_batch_semantics. Query budgets include whole
rendered response (15 guest/26 customer max, no positive linear growth,
zero standalone aggregates). Semantics: controlled expiry boundary,
no reservations, multiple active owners, released/expired excluded,
same-product distinct variants, simple product, fully reserved invalid,
saved rows, matched authoritative available, HTMX GET, no mutation.
Discount and totals checked in budget fixture.

Fresh managed commands used UV_CACHE_DIR=/tmp/gj5-uv uv run --locked --no-sync,
sequential isolated PostgreSQL:
- pytest -q -s tests/test_shopping.py -k 'cart_reservation_query_budget or cart_reservation_batch_semantics': 3 passed, 41 deselected, 1.26s.
- pytest -q tests --ignore=tests/browser: 245 passed, 16.83s, no errors/failures/skips.
- same -k concurrent: 32 passed, 213 deselected, 3.34s.
- pytest -q tests/test_shopping.py tests/test_storefront.py tests/test_catalog.py tests/test_orders.py: 141 passed, 13.31s.
- pytest -q tests/browser -k live_server_orm: 1 passed, 42 deselected, 1.39s.
- browser collection 43, 0.02s; focused cart/shopping/checkout/order_lifecycle 21/43, 22 deselected.
Ruff lint/format 116 files, Django check, migration consistency, live plan,
uv offline lock, Node standalone 2 passed (60.93ms), git whitespace passed.
No frontend changes or rebuild required. Historical Chrome 43 and responsive
80/80 not fresh post-change. Managed browser restriction not retried.
Owner-local sequential, stop on failure:
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'cart or shopping or checkout or order_lifecycle'
    uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
Expected 21/22 and 43 respectively. R5 remains pending browser acceptance.
Physical keyboard 0/25 and AT manual acceptance remain unchanged.

Fresh protected /tmp/gj9483-before.kOQnWh and /tmp/gj9483-after.6HX2e7
byte-identical to permanent archive; SHA256
fd03cd1d740aac3d65e87a391171fca04ba7b2f7797bbe4ccfd43d34b091b203.
22 groups (13 catalog, 5 shopping, 4 customer/address/geography), 100
demo products, media unchanged, zero missing. Archive untouched.
Only three pending migrations orders.0001, orders.0002, shipping.0003.
No dependencies/migrations changed, no owner DB write or backup.

Inventory 27 modified tracked + 25 untracked = 52; tests/test_shopping.py
new candidate (existing tracked module), no removals. Application change
only apps/cart/views.py; documentation here. Index empty, main 4a3c9c8.
Exact inventory:
1. README.md
2. apps/cart/services.py
3. apps/cart/views.py
4. apps/catalog/admin.py
5. apps/catalog/queries.py
6. apps/catalog/services.py
7. apps/catalog/views.py
8. apps/shipping/admin.py
9. apps/shipping/models.py
10. config/settings/base.py
11. config/urls.py
12. docs/architecture.md
13. docs/database-design.md
14. docs/decisions.md
15. docs/development-roadmap.md
16. docs/progress.md
17. docs/requirements.md
18. static/accounts/feedback.js
19. static/accounts/geography.js
20. static/storefront/shopping.css
21. templates/accounts/account_layout.html
22. templates/accounts/form.html
23. templates/base.html
24. templates/shopping/cart.html
25. tests/browser/test_controlled.py
26. tests/test_customer_accounts.py
27. tests/test_shopping.py
28. apps/orders/__init__.py
29. apps/orders/admin.py
30. apps/orders/apps.py
31. apps/orders/dates.py
32. apps/orders/management/__init__.py
33. apps/orders/management/commands/__init__.py
34. apps/orders/management/commands/expire_orders.py
35. apps/orders/migrations/0001_initial.py
36. apps/orders/migrations/0002_history_protection.py
37. apps/orders/migrations/__init__.py
38. apps/orders/models.py
39. apps/orders/services.py
40. apps/orders/templatetags/__init__.py
41. apps/orders/templatetags/order_dates.py
42. apps/orders/urls.py
43. apps/orders/views.py
44. apps/shipping/migrations/0003_cityrate_provincerate.py
45. apps/shipping/services.py
46. docs/phase-6-design-specification.md
47. docs/phase-6-verification.md
48. scripts/verification/fingerprint.py
49. templates/orders/checkout.html
50. templates/orders/detail.html
51. templates/orders/history.html
52. tests/test_orders.py

## Steps 94.10–94.11 consolidated execution (2026-12-06)

Owner supplied accepted post-migration 43 Chrome pass (62.68s), prior
245 PostgreSQL, 32 concurrent, 141 targeted, 2 JS, 80/80 responsive,
290 unique cases; backup/restore rehearsal and controlled migration
evidence located at the stated external paths. No redundant suites.
Managed PostgreSQL 17.12 reachable; Docker socket permission denied.
Runtime probe initially plugin hook did not execute (KeyError); corrected
temporary explicit settings TEST.NAME, unused name prechecked:
test_gj_phase6_4f5cd04534604bc5. Worker actual DB equals effective name,
temporary media outside original, console OTP; existing driver smoke
passed 1.35s; disposable DB removal verified. This verifies its own run,
not retrospective connections.

Original read-only smoke used PostgreSQL default_transaction_read_only=on
and actual DB identity green_jewelry. Ordinary homepage attempted session
INSERT, rejected by PostgreSQL. Kept DB read-only, temporarily used signed
cookie sessions in rendering smoke only; homepage/products/category/detail/
search/admin login all 200, storefront RTL/fa, product image 200, local
CSS/JS/font resolution and 133 annotated variants verified. No application
source changes.

Created distinct acceptance DB gj_phase6_acceptance_20261206_124903_0fed86fa
after unused name check; migrations only there, 100 demo products and sample
geography. Private external directory /tmp/gj-phase6-acceptance.Y2mTgE
(media, temporary settings, probe, seed, credential file mode 600, startup
script). Separate customer/admin/CSRF cookies, own secret, console-only OTP,
loopback. Customer 09000000003 complete with two addresses, 09000000004
incomplete; admin and view-only credentials in private credentials.txt.
Six fictional lifecycle orders (pending/cancelled/paid/processing/shipped/
delivered); artificial paid fixtures only. Kurdistan province 50000,
Saqez override 30000, threshold 500000, Sanandaj disabled, Tehran no rate,
fictional standard province city. Storefront/admin login 200 at
127.0.0.1:8001, pid 10192. Startup script verified. Temporary path subject
to cleanup; durable owner-approved external location not created.

FINAL PRESERVATION FAILED: media 149 entries/146 files exact, backup 8/8,
restoration database present. New fingerprint /tmp/gj9411-fingerprint.VFN1VB
SHA256 c69ab2a2b4330c57e2715ab1787a146b4b45cb723337a6799b77aea4f79c2f49
differs from archived fd03cd1d740aac3d65e87a391171fca04ba7b2f7797bbe4ccfd43d34b091b203.
18/22 groups match; accounts.Address and accounts.User same counts but
changed hashes, cart.CartItem 0->1, cart.MergeReceipt 1->2. Sequence
cart_cartitem_id_seq 4->5, cart_mergereceipt_id_seq 1->2 (is_called true).
Other 35 sequence states match. Full table serialization not conclusively
reproduced; follow-up command transport disconnected. Cause/time not
established; do not attribute to owner or claim no data change.
Stopped further DB writes pending investigation; attempted server shutdown
via kill -TERM 10192 was denied (EPERM); last HTTP check 200. Owner should
not perform acceptance writes until discrepancy investigated. No restore/reversal/delete attempted. Git main 4a3c9c8 empty index,
27 tracked +25 untracked candidates unchanged. Whitespace passed.
R4 setup accomplished but acceptance blocked by preservation discrepancy;
R6/R7 remain. All 18 group and 25 keyboard manual checks above remain
pending. No Phase 7/staging/commit/push/deployment.

## Step 94.12 — focused preservation discrepancy investigation (2026-12-06)

Read-only psycopg connections to green_jewelry and
gj_restore_20261206_114604_2272, enforced default_transaction_read_only=on,
REPEATABLE READ READ ONLY, UTC. Reproduced historical table hashing:
to_jsonb(row)::text ordered by serialized text COLLATE "C", UTF-8 with
newline per row (empty table hashes empty bytes). Fresh original comparison:
40 tables, 996 records, 34/40 exact table hashes/counts. Restoration
comparison accounts for 33 expected framework records (3 migrations,
6 content types, 24 permissions) and six new empty business tables.
Unexpected changes restricted to six tables:
- accounts_address: ID 3, owner 1; city_id, recipient, street changed;
  no modification timestamp; values redacted.
- accounts_user: ID 1; email, first_name, last_name, last_login changed;
  last_login 08:57:14.232998 UTC (12:27:14 Tehran).
- accounts_otpchallenge: 28->29; new challenge identifier redacted,
  created 08:57:07.485500 UTC, consumed 08:57:14.217380 UTC.
- cart_mergereceipt: ID 2, customer 1, created 08:57:14.238773 UTC.
- cart_cartitem: ID 5, cart 1 (customer 1), variant 26, quantity 1,
  created 08:57:14.262854 UTC; updated 08:57:14.262870 UTC.
- django_session: count 2 unchanged, one session key removed and one
  added; keys/content redacted. Prior positional comparison is superseded
  by actual session key-set comparison.
Sequences changed only cart_mergereceipt_id_seq 1->2 and
cart_cartitem_id_seq 4->5, both is_called true; other 35 unchanged.
All catalog, order/reservation and rate tables matched; all six Phase 6
business tables remain empty. Media/backup checks from 94.10–11 retained.

Timeline: accepted post-regression report mtime 12:22:40 Tehran;
OTP/login/merge 12:27:07–14 Tehran; acceptance DB name file created
12:49:03 and startup script 12:49:34. The timestamped login/cart records
predate acceptance setup. accounts/views.verify logs in and invokes
recover_merge; cart/services.merge creates receipt and cart line;
session replacement consistent with login rotation. Profile/address
changes consistent with ordinary edits but no modification timestamp
or request log establishing actor/time. No attribution to owner or agent.
No evidence of acceptance fixture mis-targeting. No restoration needed.

Acceptance settings independently inspected and loaded in read-only
connection: actual DB gj_phase6_acceptance_20261206_124903_0fed86fa,
six orders; /private/tmp/gj-phase6-acceptance.Y2mTgE/media separate
from original; customer/admin/CSRF cookie names gj_acceptance_customer,
gj_acceptance_admin, gj_acceptance_csrf; console OTP enabled. Startup
checks actual DB and media before runserver; seed guard requires acceptance
prefix, actual identity and separate media, empty users. Original and
restoration names fail prefix check. Listener PID 10192 on loopback 8001,
cwd actual repository, matches recorded successful startup. ps restricted
(EPERM), so live process environment cannot be independently read;
prior startup evidence and current settings/DB check support isolation.
No HTTP mutation, fixtures, migrations or broad tests repeated.

Classification B: narrow ordinary-workflow-consistent changes, actor and
profile/address edit timestamps unestablished, acceptance isolation
independently verified by startup and read-only settings/DB inspection.
Original preservation is NOT an exact match; retain discrepancy evidence,
do not reset sequences/delete records/restore. Recommend manual acceptance
on isolated 127.0.0.1:8001 only, using the verified startup script if
server stops. Do not use original development website for acceptance.
No source/test changes, no database writes, index empty, no Phase 7.

## Step 95.1 — checkout stepper and shipping investigation

Acceptance port 8001 was not listening; port 8000 ordinary server was
listening. Read-only DB inspection: acceptance Kurdistan id 1, Saqqez
city id 1 active and province active, province 50000, city override 30000,
threshold 500000, Sanandaj city id 2 disabled override, standard city id 5,
Tehran city id 3 missing rate. Acceptance fixture addresses IDs 1/2 owned
by fictional customer ID 3. Original green_jewelry has zero ProvinceRate
and CityRate rows, explaining the reported error on ordinary development
server; historical browser URL/session not independently available. No
shipping logic or rates changed. Actual quote calls: subtotal 100000 → Saqqez
30000, standard city 50000; 500000 → zero for both; Sanandaj/Tehran reject.
Restarted verified acceptance startup, PID 12164 loopback 8001; admin 200,
cart rendered stepper. Acceptance-only transactional HTTP test client selected
Saqqez, subtotal 140000, shipping 30000, HTTP 200; fixture writes rolled back
(sequence consumption in acceptance DB can persist). Original not modified.

Reusable six-stage Persian RTL stepper in templates/components/checkout_step*.html,
cart, checkout, order detail; responsive 6 desktop/3-column mobile, aria-current,
completed links only on preconfirmation pages, payment current for pending
unpaid, no fabricated success. Complete profile summary with explicit edit and
validated continue POST; selected address checked on revisit, missing selection
falls back to first; shipping error provides address return. Existing form
and CSRF safeguards preserved. Targeted tests 26 passed, 43 deselected in
1.99s; browser 43 collected, existing profile-edit selectors updated and
responsive stepper assertions added. Managed Chrome interaction not executed;
desktop/mobile measurement and screenshots pending owner-local browser run.
Ruff and whitespace checks passed. Phase 7 sandbox requirement recorded,
no payment integration or external requests.

## Steps 95.2–95.3 — standard workflow and Git readiness

Owner explicitly approved the three temporary original development shipping
records. Actual transaction committed only those records: Kurdistan province
50,000 Toman, Saqqez 30,000, both free at 500,000; Sanandaj disabled (fee
zero, no threshold). Service verification 10/10, including threshold boundary
and unavailable Sanandaj, Tehran and Rey. No third eligible Kurdistan city
in original geography, so province fallback was verified previously in the
acceptance fixture, not newly in the original DB. Owner now uses standard
development settings on port 8000, original DB/media, console OTP, and
controls server startup/shutdown. Prior isolation-only recommendation
superseded by explicit owner choice; original acceptance-era checksum is
historical, not a target to recreate. No restoration or sequence reset.

Owner-reported Step 95.2 acceptance 10/10: terminal OTP, login, stepper
appearance, stage states, profile reuse/edit, Saqqez address, shipping and
total, final review, pending order creation, mobile stepper. No other manual
checks inferred. Physical keyboard 0/25, actual screen reader and manual
no-JavaScript remain pending; other unconfirmed checks in the existing
18-group checklist remain pending. Complete those targeted outstanding
checks or explicitly approve deferral before full Phase 6 acceptance.

Step 95.3: ProvinceRate and CityRate string labels use geography;
OrderItem and InventoryReservation use historical snapshot title and
attribute/value pairs plus order reference. Explicit Persian list headers,
clickable records, joined geography/order relations, no redundant live
variant column on reservation list. Existing effective status and Jalali
dates retained; quantity Persian digits. No schema or business-rule changes.
New regression test test_admin_rate_and_reservation_labels checks labels,
historical title after catalog rename, variation formatting, list links,
detail labels, read-only permissions and expiration display.

Fresh isolated PostgreSQL tests: tests/test_orders.py -k 'admin or
test_shipping': 6 passed, 64 deselected in 1.20s; -k 'stepper or profile or
checkout_invalid_form': 2 passed, 68 deselected in 0.56s. Django check zero
issues; makemigrations --check --dry-run no changes; Ruff lint and formatting
116 files passed; uv lock --check passed; Git diff --check passed.
Focused browser selection checkout or phase6_responsive_matrix or
phase6_keyboard_reduced_motion: 17/43 collected, 26 deselected. Actual
managed Chrome not rerun due to established SIGABRT/EPERM restriction.
Owner-local command:
```bash
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'checkout or phase6_responsive_matrix or phase6_keyboard_reduced_motion'
```
Historical 26 targeted checkout tests and 43 Chrome cases are not fresh
Step 95.3 results. No owner DB writes, server control or payment integration
during Step 95.3. Phase 7 roadmap: Zarinpal sandbox, payment transaction
records, server-side verification, failures/cancellations/retries, duplicate
callbacks, transactional reservation consumption and paid fulfillment.
No staging, commit or deployment.

### Git candidate inventory (HEAD 4a3c9c8)

1. `README.md` (modified)
2. `apps/cart/services.py` (modified)
3. `apps/cart/views.py` (modified)
4. `apps/catalog/admin.py` (modified)
5. `apps/catalog/queries.py` (modified)
6. `apps/catalog/services.py` (modified)
7. `apps/catalog/views.py` (modified)
8. `apps/shipping/admin.py` (modified)
9. `apps/shipping/models.py` (modified)
10. `config/settings/base.py` (modified)
11. `config/urls.py` (modified)
12. `docs/architecture.md` (modified)
13. `docs/database-design.md` (modified)
14. `docs/decisions.md` (modified)
15. `docs/development-roadmap.md` (modified)
16. `docs/progress.md` (modified)
17. `docs/requirements.md` (modified)
18. `static/accounts/feedback.js` (modified)
19. `static/accounts/geography.js` (modified)
20. `static/storefront/shopping.css` (modified)
21. `templates/accounts/account_layout.html` (modified)
22. `templates/accounts/form.html` (modified)
23. `templates/base.html` (modified)
24. `templates/shopping/cart.html` (modified)
25. `tests/browser/test_controlled.py` (modified)
26. `tests/test_customer_accounts.py` (modified)
27. `tests/test_shopping.py` (modified)
28. `apps/orders/__init__.py` (untracked)
29. `apps/orders/admin.py` (untracked)
30. `apps/orders/apps.py` (untracked)
31. `apps/orders/dates.py` (untracked)
32. `apps/orders/management/__init__.py` (untracked)
33. `apps/orders/management/commands/__init__.py` (untracked)
34. `apps/orders/management/commands/expire_orders.py` (untracked)
35. `apps/orders/migrations/0001_initial.py` (untracked)
36. `apps/orders/migrations/0002_history_protection.py` (untracked)
37. `apps/orders/migrations/__init__.py` (untracked)
38. `apps/orders/models.py` (untracked)
39. `apps/orders/services.py` (untracked)
40. `apps/orders/templatetags/__init__.py` (untracked)
41. `apps/orders/templatetags/order_dates.py` (untracked)
42. `apps/orders/urls.py` (untracked)
43. `apps/orders/views.py` (untracked)
44. `apps/shipping/migrations/0003_cityrate_provincerate.py` (untracked)
45. `apps/shipping/services.py` (untracked)
46. `docs/phase-6-design-specification.md` (untracked)
47. `docs/phase-6-verification.md` (untracked)
48. `scripts/verification/fingerprint.py` (untracked)
49. `templates/components/checkout_step.html` (untracked)
50. `templates/components/checkout_stepper.html` (untracked)
51. `templates/orders/checkout.html` (untracked)
52. `templates/orders/detail.html` (untracked)
53. `templates/orders/history.html` (untracked)
54. `tests/test_orders.py` (untracked)

54 candidates: 27 tracked modifications, 27 untracked. No deletions or staged files.

## Step 96 — final focused owner acceptance and Git checkpoint preparation

Owner-reported final local Chrome execution:
```bash
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k 'checkout or phase6_responsive_matrix or phase6_keyboard_reduced_motion'
```
Actual result: 17 passed, 26 deselected in 28.54s. Administration inspection
3/3 passed: inventory reservations, province rates, city rates. Step 95.2
focused checkout acceptance 10/10 and original development shipping service
verification 10/10 retained. Earlier regression results are historical,
not newly executed. Owner accepts the checkout and administration corrections.

Owner explicitly defers to Phase 9: 25 physical native-select keyboard
checks (0/25 executed), actual screen-reader testing, manual no-JavaScript
acceptance and comprehensive accessibility/performance audits. None is
recorded as passed. Other unconfirmed manual requirements in the existing
18-group checklist remain separately outstanding.

Phase 6 implementation and focused acceptance complete. Git checkpoint
pending owner execution. Phase 7 ready for separate implementation
authorization; Zarinpal sandbox first. No Phase 7 work started.
Standard development workflow unchanged: port 8000, green_jewelry,
default development settings, original media, owner-controlled server,
console OTP, isolated PostgreSQL tests. No database/media writes or server
control performed in Step 96. No regression reruns or migrations required.

Git baseline verified: main, HEAD 4a3c9c8, empty index, 27 modified tracked
and 27 untracked nonignored files (54 total); exact inventory above
unchanged. Proposed commit: Implement checkout, order management and
inventory reservations through Phase 6. Owner will stage individual paths
and commit locally; no push or deployment.
