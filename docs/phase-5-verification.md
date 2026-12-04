# Phase 5 — Implementation and verification

Baseline: main, Phase 4 closed at 30ed9d4; initial isolated PostgreSQL
regression: 129 passed in 6.50 seconds. Phase 5 is uncommitted and owner
acceptance is pending.

Implemented additive cart and wishlist tables, session guest cart,
customer-row locking, merge receipts, saved-item movement, current catalog
pricing, generic hidden-product rows, shopping routes, forms and counters.
The shopping CSS extends the existing editorial design instead of replacing
it. Existing photographs and catalog identifiers are retained. No checkout,
shipping, coupons, inventory reservation or payment is introduced.

Initial implementation regression: 133 passed in 7.15 seconds (four new
shopping cases: guest bounds/totals, authenticated save/restore/favorites,
idempotent merge, hidden-item retention). One prior storefront markup assertion
was updated to expect the newly enabled shopping links.

Actual isolated browser evidence: guest add from a product card rendered a
cart line, price, summary and counter. Further browser results and screenshots
are not independently available in the retained output; do not count them as
passed. Full responsive and interaction acceptance remains necessary.

Development database was not migrated or populated by this implementation;
browser and regression fixtures use isolated PostgreSQL databases. No fresh
pre-change Phase 5 fingerprint was captured; a historical Phase 4 comparison
is not a substitute for that baseline.

Pending: full master-prompt coverage review, browser screenshot coverage,
owner acceptance, owner application of additive migrations and final commit.

## Continuation verification

Recovered main at 30ed9d4, empty index. Fresh isolated baseline: 133 passed
in 7.18 seconds. Before further changes, captured 13 deterministic catalog
hashes and media byte hash; final comparison was identical, 0 missing files.
Historical pre-Phase-5 baseline limitation remains. Demo dry run: 100 existing,
zero creations, conflicts or skips. Development migrations remain unapplied.

Corrections: authenticated customer-bound merge retry after transactional
database failure, receipt rollback, explicit cap notification, current stock
when adjusting merges, one-time pending intent processing, strict wishlist
operation validation, mobile shopping labels, idempotent feedback setup after
HTMX swaps. Guest session concurrency remains ordinary last-write-wins:
competing session saves can overwrite each other; persistent customer changes
serialize on customer row. Receipt is retained indefinitely with customer
lifetime; no cleanup job introduced. Logout discards session-bound recovery.

Final suite: 145 passed in 7.52 seconds, zero failures/skips. Added 12 cases
including two separate-connection concurrent additions (first cart and
near-stock ceiling), rollback/retry, cross-customer receipt replay, protected
catalog deletion, failed saved restore, invalid quantities, CSRF, forged
price, guest isolation, read-only quantity and invalid totals. Ruff passed
92 files; Django checks, migration consistency, uv lock, npm dependency
tree, Tailwind build, JS syntax, Compose config and Git whitespace passed.
Pending migrations: cart.0001_initial and wishlist.0001_initial only.

Actual browser: isolated 100-record PostgreSQL fixture; guest card addition,
quantity increment and submit, counter update, clear dialog opening,
cancellation preserving row, confirmation removing all rows and empty state
passed. At browser width 480px, document width 480px, one column 441.609px,
both stepper buttons 44x44. HTMX transport was not independently established
by the browser evaluator; do not infer it from successful quantity update.
Eight requested width measurements, authenticated browser workflows and
screenshot package are unverified. No-JS, reduced-motion and full accessibility
browser matrix remain unverified.

## Remaining requirement-gap audit

Verified: existing 133 tests, core guest/persistent cart, selected wishlist
and saved operations, merge rollback and retry, receipt identity, initial
and near-stock concurrent additions, catalog protection, basic HTTP security,
read-only catalog/media preservation, technical checks.

Partial: comprehensive pricing schedules and variant permutations; all
concurrent update/remove/clear, merge, wishlist and saved races; OTP and
session cleanup failure end-to-end; guest observed price-change notices;
HTMX add/favorite fragment and failure handling, focus, stale responses;
all browser and responsive scenarios beyond those explicitly listed.
Persistent model uniqueness and positive checks reviewed in source, but
not every constraint individually tested. Existing administration feedback
path reviewed; not exhaustively browser-tested. No formal Phase 5 closure.

No staging, commit, deployment or Phase 6. Owner migration only after backup
and review; Phase 5H remains pending.

## Intended staging candidates (not staged)

Modified tracked:
~~~
README.md
apps/accounts/views.py
apps/catalog/views.py
assets/css/store.css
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
templates/shopping/action.html
templates/shopping/cart.html
templates/shopping/clear.html
templates/shopping/favorite.html
templates/shopping/quantity.html
templates/shopping/row.html
templates/shopping/wishlist.html
tests/test_shopping.py
~~~

Total candidates:       43

## Cart rendering correction and concurrency continuation

Owner screenshot showed unstyled shopping rows. Existing generated stylesheet
on disk contained cart selectors, so the exact reason for the owner's earlier
rendering is not proven. Shopping-specific CSS now lives in directly served
static/storefront/shopping.css, linked after generated CSS with a revision
query. Updated row and summary design retains the accepted palette and images.
No new dependency or migration.

Fresh baseline: 145 passed in 8.12 seconds. Added nine separate-connection
race tests: absolute updates, remove/update, clear/add, duplicate merge,
duplicate favorite, favorite/remove, duplicate save, duplicate restore,
save/restore. All passed; focused shopping suite 25 passed in 1.75 seconds.
Existing two cart-addition races retained. Persistent operations serialize
by customer lock; opposing operations may finish in either valid serial
order. No universal deadlock guarantee. Guest sessions remain last-write-wins.

Actual isolated cart screenshots inspected at 480 and 1440px. Computed style:
grid row, sage rgb(230,238,229), 80px mobile image, 44x44 buttons. Cart
measurements: viewport/document width and grid tracks:
320/320 288; 375/375 343; 390/390 358; 768/768 450.562+225.281;
1024/1024 600.758+300.383; 1280/1280 757.328+378.664;
1440/1440 778.664+389.336; 1920/1920 778.664+389.336.
At 768/1024 active column x287/382 versus summary x31/41; y aligned.
At mobile widths summary follows rows. No horizontal overflow at measured
widths. These measurements apply to cart, not wishlist. Screenshot export
package unavailable; browser screenshots were directly inspected.

Final full PostgreSQL suite 154 passed in 10.31 seconds, no skips/failures.
Ruff 92 files, Django checks, migration consistency, npm tree/build, uv
lock, JS syntax, Compose config, whitespace and demo dry run passed.
Both migrations remain unapplied. All 13 catalog hashes and media bytes
matched both previous continuation and new baseline; no missing media;
100 demo products unchanged. Historical initial fingerprint gap unchanged.

Still outstanding: full authenticated browser matrix, wishlist responsive
matrix, complete screenshot package, actual HTMX transport and failure/
stale-response verification, no-JS browser matrix, full pricing and OTP
failure scenarios. No owner acceptance or closure claimed.

## Updated candidate list
~~~
README.md
apps/accounts/views.py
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
Total:       44

## Wishlist and notification correction

Baseline recovered: main 30ed9d4, empty index, 154 passed in 8.93 seconds.
Both development migrations are still unapplied. Wishlist route resolves:
anonymous redirects to OTP with return path; authenticated isolated request
returns 200. Missing relation error is expected if authenticated browsing
uses the unmigrated development database; exact owner error text not supplied.
Do not apply development migrations automatically. Owner should back up then
run migrate locally. Shared toast closes manually or automatically at 3000 ms
for all levels; focus moves to main only if the removed toast held focus.
Feedback script URL revision incremented to avoid stale browser assets.

Added seven HTTP cases: new/existing customer OTP merge (including incorrect
OTP, rotation, stock cap, pending favorite, logout isolation), four discount
period/type cases, wishlist route/empty/lazy cart. Focused shopping 32 passed
in 1.85s; final isolated PostgreSQL 161 passed in 9.04s. Existing concurrency
cases retained. No failures/skips. All technical commands passed, including
isolated collectstatic (both directly served shopping CSS and feedback JS
copied), findstatic, 92 Ruff files, dependency/build/JS/Compose/migration
checks. Demo dry run 100 existing, zero creations/conflicts/skips.
All 13 hashes and media bytes matched new and previous continuation baselines.
No missing referenced files.

Actual isolated browser: anonymous wishlist redirected to OTP; test OTP
authentication returned to empty wishlist, login toast close button visible,
later toast absent; product-card favorite selected and counter one; wishlist
persisted across navigation; simple item added to cart, saved collection
received item and active count zero, restoration returned active count one;
favorite removal resulted in empty wishlist and counter zero. Screenshot of
375px wishlist inspected; desktop capture after resize was incomplete.
Responsive wishlist computed width/document width equal at all requested
widths. Grid tracks: 320 138x2; 375 165.5x2; 390 173x2; 768 225.281x3;
1024 300.375/300.383/300.383; 1280 276.805x4; 1440 and 1920 314.398x4.
Cart previously measured matrix unchanged. No screenshot export package.

Remaining unverified: exact manual close and timing measurement, complete
authenticated/relogin/admin browser scenarios, true HTMX transport and network
failure/stale responses, browser JS-disabled and keyboard/reduced-motion
matrix, complete screenshot coverage, remaining pricing/OTP failure permutations.
No claim of full Phase 5 acceptance. Candidate count 44, same exact list above.

Phase 5.1: server-resolved automatic variation selection, serialized automatic cart quantities, variant-preserving cart links and shared editorial button styles. See docs/phase-5.1-verification.md for 163-test result, browser evidence and remaining acceptance gaps.

Phase 5.2: owner Phase 5.1 acceptance 29/29; automatic OTP submission with inline server errors and safe status reconciliation, shared logout button and modal focus management. See docs/phase-5.2-verification.md. Phase 5 remains open.

Phase 5.3: owner verification 51/51 across 5.1 and 5.2; compact logout relocated to hamburger, categories collapsed on menu opening. Final isolated suite 167 passed. See docs/phase-5.3-verification.md for exact evidence and limitations.

Phase 5 scope frozen; owner acceptance 65/65. Final technical continuation: 174 PostgreSQL and two Node coordination tests passed; HTMX transport ordering guard and failure feedback added. See docs/phase-5-final-verification.md for evidence and remaining closure blockers.

## Phase 5 formal technical acceptance — 2026-12-04

Phase 5 implementation and technical acceptance are complete; repository commit remains pending owner authorization. Phase 6 is not started. Earlier interim status and test failures above are historical evidence. Owner acceptance: Phase 5.1 29/29, Phase 5.2 22/22, Phase 5.3 14/14 (65/65 combined). All 16 controlled browser cases passed owner-locally in 17.14s, and all seven documented limitations were explicitly accepted. See [final verification](phase-5-final-verification.md) for evidence, limitations and final inventory.
