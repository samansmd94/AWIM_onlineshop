# Phase 5.2 — Authentication UX and button consistency

Baseline main 30ed9d4, empty index, 163 PostgreSQL tests in 8.99s.
Owner-reported Phase 5.1 acceptance 29/29 passed, zero failed/unverified;
this is owner evidence, not agent/browser automation. Both shopping migrations
already applied; no migration or dependency introduced.

Header and dashboard logout use shared destructive-outline button and local
logout icon. Shared modal tracks invoking trigger, restores focus once;
POST/CSRF confirmation and independent sessions unchanged. Generic clear
fallback and hidden wishlist removal now use destructive buttons.
Normal navigation links retained. OTP form progressively enhances existing
POST endpoint; exact normalized five digits trigger one fetch, pending input
read-only, unchanged rejected code suppressed, errors from server form shown
inline, safe GET retry on uncertain transport (no automatic replay). Success
JSON contains validated redirect; ordinary POST redirect retained. No changes
to OTP digest, expiry, attempts, issuance/rate limits, consumption or provider
settings. Native no-JS submit remains visible prior to enhancement.

Actual isolated browser (test-only provider): fallback hidden, four digits
did not submit, wrong five digits displayed inline error and editable field,
corrected Persian leading-zero code automatically authenticated. Header logout
computed 44px high, 11px radius; dashboard confirmation opened, cancel closed
and restored focus to dashboard trigger; confirm logged out. At all eight
requested widths (320,375,390,768,1024,1280,1440,1920), account document
width equaled viewport, logout height 44px; OTP document width equaled
viewport, input 246px at 320 and 256px at remaining widths. Screenshot capture
after resize was clipped; no reliable downloadable screenshot package.
Actual OS autofill, paste, expired and exhausted browser cases, exact request
counts, controlled network failure, pointer hover, no-JS browser, keyboard
Escape and reduced motion, full relogin/admin and prior HTMX transport matrix
remain unverified. Existing server tests cover OTP constraints, session
isolation and merge; do not equate these to browser verification.

166 PostgreSQL tests passed in 8.47s, zero failures/skips; three newly added
enhanced response tests for ASCII/Persian/Arabic leading-zero codes and
reconciliation GET. Existing concurrency coverage retained. Ruff 93 files,
Django checks, empty migration plan, uv lock, npm consistency, Tailwind build,
JS syntax, findstatic, isolated collectstatic, Compose and whitespace passed.
Catalog/media hashes match fresh baseline; 100 demo products preserved,
zero missing media. No development shopping records modified.

## Exact staging candidates (not staged)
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
templates/accounts/dashboard.html
templates/accounts/verify.html
templates/base.html
templates/catalog/detail.html
templates/components/header.html
templates/components/icon.html
templates/components/product_card.html
tests/test_customer_accounts.py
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
docs/phase-5.2-verification.md
static/accounts/otp-auto.js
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
Total:       53

Phase 5.3: owner verification 51/51 across 5.1 and 5.2; compact logout relocated to hamburger, categories collapsed on menu opening. Final isolated suite 167 passed. See docs/phase-5.3-verification.md for exact evidence and limitations.

## Phase 5 formal technical acceptance — 2026-12-04

Phase 5 implementation and technical acceptance are complete; repository commit remains pending owner authorization. Phase 6 is not started. Earlier interim status and test failures above are historical evidence. Owner acceptance: Phase 5.1 29/29, Phase 5.2 22/22, Phase 5.3 14/14 (65/65 combined). All 16 controlled browser cases passed owner-locally in 17.14s, and all seven documented limitations were explicitly accepted. See [final verification](phase-5-final-verification.md) for evidence, limitations and final inventory.
