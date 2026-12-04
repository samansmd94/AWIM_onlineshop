# Phase 5.1 — Shopping UX refinements

Baseline main 30ed9d4, empty index, 161 PostgreSQL tests in 9.23s.
Owner has applied both shopping migrations; no new migration or dependency.
All catalog/media fingerprints captured before and after match. Demo dry run
100 existing, zero conflicts; no missing referenced media. No development
shopping records modified by this work.

Implemented live variant selection JSON endpoint using public product scope,
active variants and existing effective_price service, capped quantity.
Selection revision and abort protect read-only requests; purchase disabled
while unresolved. Gallery retained. Simple product uses hidden variant ID.
GET variation and POST cart forms remain available without JS; quantity
purchase field remains visible in no-JS mode. Cart image and title use
same validated public detail URL (active variant parameter where possible).
Automatic cart absolute updates serialized in document, direct input
debounced 400ms; queued values reapplied after authoritative rendered response.
No intermediate success toast; invalid input inline error, fetch failure
restores last known quantity and requests refresh (commit outcome may be
uncertain). Existing HTMX non-quantity actions retained. Shared button
stylesheet maps existing semantic classes, primary green, outline, sage,
ghost, destructive and 44px icon styles, 200ms desktop hover, focus and
reduced-motion rules. CSS served directly with revision query.

Actual isolated browser: variable selection button hidden; selection pending
disabled purchase then resolved price 1,218,000 and stock available; added
selected variant, cart fallback button hidden; plus 1 to 2 total 2,436,000,
minus 2 to 1; direct Persian ۳ updated count and total 3,654,000; image
navigation returned selected gold variant. Card computed green rgb(75,104,88),
radius 11px. Product and cart mobile screenshots inspected, not exported.
Cart measured viewport/document width equal at 320,375,390,768,1024,1280,
1440,1920; 44px steppers observed; previous grid tracks maintained.
Other interfaces not remeasured at every width. Actual hover, rapid requests,
network failure, JavaScript-disabled, keyboard/reduced-motion and full
authenticated/admin browser matrix unverified. Prior Phase 5 verification
limitations remain, not accepted.

163 PostgreSQL tests passed in 8.99s, zero failed/skipped; 2 new tests for
live selection, unavailable/hidden, link destination and automatic mutation
validation. Existing concurrency tests retained. Ruff 92 files, uv lock,
npm consistency, build, JS syntax, Git whitespace, Compose, Django checks,
migration consistency and empty migration plan, demo dry run, findstatic
and isolated collectstatic passed. No staging, commit, deployment or Phase 6.

## Exact candidate list
Modified tracked:
~~~
README.md
apps/accounts/views.py
apps/catalog/urls.py
apps/catalog/views.py
config/settings/base.py
config/urls.py
docs/architecture.md
docs/database-design.md
docs/decisions.md
docs/development-roadmap.md
docs/progress.md
docs/requirements.md
static/accounts/feedback.js
static/storefront/store.js
templates/accounts/account_layout.html
templates/base.html
templates/catalog/detail.html
templates/components/header.html
templates/components/product_card.html
tests/test_storefront.py
~~~
Untracked nonignored:
~~~
apps/cart/__init__.py
apps/cart/context.py
apps/cart/migrations/0001_initial.py
apps/cart/migrations/__init__.py
apps/cart/models.py
apps/cart/services.py
apps/cart/urls.py
apps/cart/views.py
apps/wishlist/__init__.py
apps/wishlist/migrations/0001_initial.py
apps/wishlist/migrations/__init__.py
apps/wishlist/models.py
apps/wishlist/urls.py
apps/wishlist/views.py
docs/phase-5-design-specification.md
docs/phase-5-verification.md
docs/phase-5.1-verification.md
static/storefront/buttons.css
static/storefront/shopping.css
templates/shopping/action.html
templates/shopping/cart.html
templates/shopping/clear.html
templates/shopping/favorite.html
templates/shopping/quantity.html
templates/shopping/row.html
templates/shopping/wishlist.html
tests/test_shopping.py
~~~
Total:       47

Phase 5.2: owner Phase 5.1 acceptance 29/29; automatic OTP submission with inline server errors and safe status reconciliation, shared logout button and modal focus management. See docs/phase-5.2-verification.md. Phase 5 remains open.

## Phase 5 formal technical acceptance — 2026-12-04

Phase 5 implementation and technical acceptance are complete; repository commit remains pending owner authorization. Phase 6 is not started. Earlier interim status and test failures above are historical evidence. Owner acceptance: Phase 5.1 29/29, Phase 5.2 22/22, Phase 5.3 14/14 (65/65 combined). All 16 controlled browser cases passed owner-locally in 17.14s, and all seven documented limitations were explicitly accepted. See [final verification](phase-5-final-verification.md) for evidence, limitations and final inventory.
