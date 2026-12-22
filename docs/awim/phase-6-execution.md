# Phase 6 execution

Master scope follows the owner's Phase 6 authorization, sections 1–56. Use Git history and this log to resume. No push, deployment, live providers, real selling or Phases 7–9. Historical stage-d audit text files stay untracked.

## 6.2.2 closure

Base 906305f1fefa585b983ce8638880a019b237d268. Accepted lifecycle implementation (19 files listed by git show --stat), plus this log and templates/admin/base_site.html linking the existing icon. Catalog 0009 already applied. No dependencies changed.

Fresh baseline on green_jewelry cluster 7714222304223326245 after owner lifecycle checks for #303. Eight active categories, 39 published previews, five archived, zero drafts, 44 parents, zero selling, 27 variants and 45 images. #303 published and disabled, #305 absent. 17 orders, 18 items, 18 reservations, 41 order history rows, 16 attempts and 13 mock receipts. Aggregate SHA256 of 39 business tables 2fe439c8570b83268e23c6797375265bc3028e2820ce7572f9bf9922f5b20230. 507 media paths and hashes 99f5b5832cbcb0a4d7bbbee498b420e90bb3b293fe1aa536c2157f6bdf9f477e.

POSTGRES_DB=gj_master_notice uv run --locked pytest -qs tests/browser --browser-channel chrome -k 'product_lifecycle or product_readiness or order_admin' --tb=short passed 5 (79 deselected) before and after favicon fix, 15.09 and 14.18 s. Temporary diagnostic classification removed. Chrome no longer requested missing /favicon.ico. Remaining notice comes from Django 5.2 RelatedObjectLookups.js line 215 popup cleanup listener using unload, disabled by Chrome policy. No vendor patch, policy relaxation or error suppression. Popup cleanup behavior remains browser-dependent.

Next 6.2.3 duplication and preview, then departments, bilingual editing, media, integrated catalog regression and commit. Pending 6.3 inventory/prices, 6.4 CSV, 6.5 operations, 6.6 settings/SEO, 6.7 verification and 6.8 owner review.

## Context checkpoint during 6.2.3

6.2.2 closed locally at e0c56ce2e6caea7f025a8d2665952301db59db8d. No push. 6.2.3 work remains unstaged for integrated catalog verification. AuthoringAdmin and copies.duplicate_product implement signed saved-source duplication, zero-stock draft creation, independent validated storage copies with rollback cleanup and staff-only FA/EN storefront previews. Existing public media URLs remain accessible independently of private HTML. Storage deletion failures are logged and may need operator cleanup. Duplicate submission protection currently depends on the generated slug remaining present.

POSTGRES_DB=gj_author uv run --locked pytest -q tests/test_catalog_authoring.py tests/browser --browser-channel chrome -k authoring --tb=short passed 10 with 84 deselected in 4.66 s after expanding initial coverage. Ruff fixed import order and formatting resolved a long line. Final uv run --locked checks passed for manage.py check, makemigrations --check --dry-run, migrate --check, ruff check and ruff format --check. msgfmt --check on Persian catalogs and git diff --check passed. Repeat read-only baseline matched both SHA256 values above, catalog counts and four historical audit hashes. Admin list 10 queries, #303 and #265 change pages 28 each.

Resume on feature/v2-motion-marketplace. Check git status -suall, git diff and untracked authoring.py, copies.py, duplicate.html and test_catalog_authoring.py before editing. Retain all work and exclude the four audit files. Re-read master authorization sections 14–56. Finish 6.2.3 by checking replay after slug edits, public discovery and customer isolation coverage, then rerun the command above. Proceed to section 15, inspect apps/catalog/departments.py, department_stories.py and navigation consumers before configurable departments. Continue through the remaining stages listed above. No integrated catalog commit until 6.2.7 verification.

## 6.2.3 continuation

Recovered master sections 14–56 in phase-6-master-remaining.md. The current continuation instructions supersede older stop points. Verified e0c56ce2e6caea7f025a8d2665952301db59db8d, empty index and expected 8 modified plus 4 new implementation files and four excluded audits. Docker PostgreSQL healthy, cluster, business and media digests and audit hashes matched. uv lock --check and npm ci --dry-run --offline --ignore-scripts --no-audit passed.

Updated apps/catalog/authoring.py, copies.py and tests/test_catalog_authoring.py. Creation history records an operation UUID checked under the source lock even after slug edits. Keep creation logs for at least the signed ticket lifetime (900 seconds). Public listings, suggestions, related products, quick view, selection, recent products and sitemap all use public_products. No product feed route exists. Private pages omit commercial controls and are never cached. Direct storage URLs remain accessible. Tests cover draft and archive discovery, SQL write detection, simultaneous and independent submissions, stale versions, identifier substitution, permission loss, media failure, desktop and mobile.

POSTGRES_DB=gj_author uv run --locked pytest -q tests/test_catalog_authoring.py tests/browser --browser-channel chrome -k authoring --tb=short initially 12 passed and 2 fixture failures from duplicate seeded category. Reusing that category gave 14 passed, 84 deselected in 5.22 s. Django checks, migration consistency, Ruff check and format, Persian msgfmt and Git whitespace passed. Next section 15, configurable departments.

## 6.2.4 and 6.2.5

Updated catalog models, admin, departments, department_stories, views, storefront tags, bilingual.py, copies.py, home/story, product and shopping image templates, Persian catalogs and tests/test_{presentations,catalog_product_admin,catalog_authoring}.py. Built-ins are deterministic defaults. Add a presentation using the matching key to override a default. New keys start inactive. Original motion is restricted to known assets. Still covers can use validated uploaded artwork. Navigation and homepage visibility are separate. Removed unused detail category fetch to retain query bound. English queue uses product and optional populated metadata, category name, specifications and image alt gaps. It does not affect readiness or publication.

POSTGRES_DB=gj_presentation uv run --locked pytest -q --ignore=tests/browser -k 'department or storefront or presentations or authoring' --tb=short initially 3 failures (requestless template, admin menu and query bound), then 42 passed, 512 deselected in 4.44s. POSTGRES_DB=gj_bilingual uv run --locked pytest -q --ignore=tests/browser -k 'department or storefront or presentations or authoring or catalog_product_admin or bilingual' --tb=short initially 69 passed and one Persian menu expectation failed, then 70 passed, 485 deselected in 9.76s.

Reviewed isolated migrations, uv run --locked manage.py migrate catalog 0011 --plan and --noinput applied 0010_department_presentation and 0011_english_image_text. Empty new table and all 45 alt_en blank. First comparison SQL had malformed quoting, corrected read-only comparison excluding only that table and new column matched the original 39-table SHA256, all 507 media and four audit files. Reversing migrations would drop new fields and settings, export those before any separately authorized rollback. Next section 17 media.

## 6.2.6 and integrated verification in progress

apps/catalog/renditions.py, management/commands/catalog_media.py, storefront tags, product_card, product_gallery, static/storefront/store.js and tests/test_catalog_authoring.py support optional precomputed 96/400/800 width WebP images and original zoom. Uses immutable Django file names. No write during rendering. uv run --locked manage.py catalog_media reported 45 referenced, 462 uncertain. Uncertain entries are not safe deletion decisions. No development generation. Explicit --generate only on isolated fixtures, validates sources and skips existing renditions. Existing ordering, cover rules and upload checks retained. Smaller originals may be inspected again on subsequent generation. Current media remains public.

npm run build passed. node --test tests/*.cjs passed 5, zero skips in 53.91 ms. Django, Ruff, migration checks, msgfmt and git diff --check passed. POSTGRES_DB=gj_integrated uv run --locked pytest -q --ignore=tests/browser --tb=short first run 554 passed and two failed in 64.92s. Updated tests/test_orders.py to require the new fingerprint group. tests/test_reviews.py and scripts/verification/fingerprint.py now compare the pre-translation schema explicitly, omitting the new presentation model and alt_en only for the historical migration test. Default verification includes new data.

## 6.2.7 integrated catalog checkpoint

Full repeat POSTGRES_DB=gj_integrated uv run --locked pytest -q --ignore=tests/browser --tb=short passed 556 in 65.16s. POSTGRES_DB=gj_integrated_browser uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short passed 86 in 170.77s. Neither reported skips. Browser tests ran with pytest capture, so these results do not certify a clean console. Final Django, migration, Ruff, translation and whitespace checks passed. Same original business/media hashes and four historical audits. No live providers. Full manifest available through git show --stat of the integrated commit. Continue with section 19, wrapping existing adjust_stock, save_variant and locked payment consumption with atomic history. No retrospective events.

## Phase 6.3

Integrated catalog commit f5666d1089e9e390b56936e3f065e8cb253ccc14. Catalog admin, models, ledger and services, payment verification, Persian catalogs, migration 0012 and catalog, commercial history, order, review and payment tests changed. Shared append-only history stores identifiers as snapshots so authorized SKU retirement and product deletion do not rewrite evidence. PostgreSQL trigger rejects updates and deletes. Stock and regular price history use the existing locked transactions. Payment entries use unique order item keys. Reservations alone do not change physical history. Existing admin changes require a reason and price confirmation. Initial quantities have a separate movement type. No retroactive opening rows. Bulk operations must provide actor, reason, source and unique action identifiers. Direct ORM writes outside services are not a supported adjustment workflow.

After an approval service usage interruption, resumed verification. POSTGRES_DB=gj_history uv run --locked pytest -q --ignore=tests/browser --tb=short passed 556 in 54.40s. POSTGRES_DB=gj_ledger uv run --locked pytest -q tests/test_commercial_history.py --tb=short passed 2 additional tests in 1.83s. Reviewed uv run --locked manage.py migrate catalog 0012 --plan then applied --noinput. Empty history and presentation tables. Original 39-table projection and 507 media hashes identical immediately before and after. #303 published, #305 absent, selling count zero. Four excluded audits matched. No reversal authorized, reversing would drop new history so preserve it before any rollback. Django system, makemigrations --check --dry-run, migrate --check, Ruff, msgfmt and git diff --check passed. Next sections 24–28 CSV portability.

## Phase 6.4

6.3 commit 41d431b34d064c33b64088dbea199ef484c82c67. Catalog admin, csv_admin, portability, two Admin templates, Persian catalogs, tests/test_portability.py and catalog-csv.md. Superuser-only bounded CSV import uses signed per-user plans, 15-minute confirmation, transaction locks, replay receipts in Admin history and existing SKU, stock and pricing services. See catalog-csv.md for limitations. No migration. No imports on development. POSTGRES_DB=gj_csv uv run --locked pytest -q tests/test_portability.py --tb=short passed 3 in 1.57s. After adding rollback and expanding stale detection, POSTGRES_DB=gj_csv uv run --locked pytest -q tests/test_portability.py tests/test_catalog_product_admin.py tests/test_commercial_history.py tests/test_payments.py --tb=short passed 59 in 9.18s. Django, migrations, Ruff, msgfmt and whitespace passed. Next sections 29–37 operational dashboard and workflows.

## Phase 6.5

CSV checkpoint 53d5c6d0907f6e3689c69ddf7dcab389cde6edd0. Existing order Admin retains customer mobile lookup, order history, tracking and guarded fulfillment. Existing review moderation retained. New operations dashboard links to staff queues. Production amounts use verified_attempts with production evidence only, once per paid order. Totals include shipping. Date filters apply to verification time in Tehran. Live queues include simulated data. Product quantities use snapshot labels, categories are current associations only and detached items may lack one. Top 20 groups shown. Order desk decisions are internal only and never issue refunds. Recheck limited to confirmed mock attempts, other attempts inspection only. Notification events capture simulated delivery once per history row without using OTP transport or claiming external delivery.

POSTGRES_DB=gj_ops uv run --locked pytest -q tests/test_operations.py tests/browser --browser-channel chrome -k 'operations or order_admin' --tb=short passed 4 browser cases including mobile, 84 deselected, one fixture failure in 12.80s. Fixed test to use password login. POSTGRES_DB=gj_ops uv run --locked pytest -q tests/test_operations.py tests/test_orders.py tests/test_reviews.py tests/test_payments.py --tb=short initially 155 passed, one schema comparison failure. Accounted for the new table during reversal while retaining exact final catalog equality. Added production evidence projection fixture. Rerun passed 157 in 17.35s. Reviewed and applied orders 0005_operational_event after isolated tests, zero new rows. Preserve event records before any rollback. Original hashes matched. Django, migration, Ruff, msgfmt and whitespace checks passed. Manifest in scoped commit. Next sections 38–43.

## Phase 6.6

6.5 checkpoint b35d6019d43f48606929053aa380b95f3cecee2b. Store app singleton, revision-only policy administration with separate publication permission, and former slug mapping by ID and creation timestamp. Redirects only to current public targets, current slugs take precedence. New orders and new payment attempts check suspension with a transaction-scoped shared advisory lock. Previously initiated verification remains active. Contact information and announcements use escaped text. No credentials stored. Existing cookie-selected languages share public paths. Separate English /en/ paths would require an explicit routing migration, distinct canonical paths, switcher changes and reciprocal hreflang. Deferred to owner decision, no invented alternates.

POSTGRES_DB=gj_store uv run --locked pytest -q --ignore=tests/browser --tb=short initially 565 passed, two failures in 57.67s. Corrected missing Product import and removed unused listing option prefetch to retain query limit. POSTGRES_DB=gj_store_ui uv run --locked pytest -q tests/test_store_settings.py tests/browser --browser-channel chrome -k 'store_settings or bilingual_header or mobile_language' --tb=short passed 6, 85 deselected in 11.86s. POSTGRES_DB=gj_store uv run --locked pytest -q tests/test_store_settings.py tests/test_storefront.py tests/test_orders.py tests/test_payments.py --tb=short passed 127 in 11.66s. Reviewed and applied store 0001 after isolated tests. Three empty tables, original business and media SHA256 matched, no store information invented. Reversal drops settings and revision history so export before any authorized reversal. Django, migration, Ruff, msgfmt and Git checks passed. Next sections 44–49 integrated verification.

## Phase 6.7 verification

6.6 checkpoint ee79966479c768adc3d718bb6f5b5e28a01b81ad. See phase-6-security.md and phase-6-performance.md. Changed inventory filtering and unsorted listing selection, bounded CSV reads, added ticket integrity and browser confirmation tests, Persian digits, preview price unit and operational controls. Catalog CSV regression passed 4 in 1.69s after prefetch changes. First integrated cycle passed 568 non-browser in 79.99s and 88 Chrome in 154.42s. Two additional CSV browser cases passed in 4.99s, 88 deselected. These overlap the final cycle.

Targeted diagnostic POSTGRES_DB=gj_phase6_notices uv run --locked pytest -qs tests/browser --browser-channel chrome -k 'operations_overview or authoring or bilingual_header' --tb=short passed 6 twice, 82 deselected, in 17.24 and 15.64s. Four messages classified as Django RelatedObjectLookups.js zero-based 214 unload policy, no static errors or page exceptions in this sample. Temporary console classification removed and file verified unchanged. Eight isolated screenshots at /private/tmp/awim-phase6-evidence outside Git. Synthetic staff, white fixture image and no real transactions.

Final commands after refinements

```sh
uv lock --check
npm ci --dry-run --offline --ignore-scripts --no-audit
npm run build
uv run --locked manage.py compilemessages -l fa --verbosity 0
uv run --locked manage.py check
uv run --locked manage.py makemigrations --check --dry-run
uv run --locked manage.py migrate --check
uv run --locked manage.py showmigrations store catalog orders
uv run --locked ruff check
uv run --locked ruff format --check
for f in locale/fa/LC_MESSAGES/*.po; do msgfmt --check "$f" -o /dev/null; done
git diff --check
node --test tests/*.cjs
POSTGRES_DB=gj_phase6_final uv run --locked pytest -q --ignore=tests/browser --tb=short
AWIM_PHASE6_SCREENSHOTS=/private/tmp/awim-phase6-evidence POSTGRES_DB=gj_phase6_browser uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
```

All passed. Ruff 226 files formatted. No pending migrations. JS 5 in 63.32 ms. PostgreSQL 568 in 81.12s. Chrome 90 in 155.94s. No skips, failures or deselections in final suites. Benchmark separate. No live calls.

Read-only green_jewelry cluster 7714222304223326245 rechecked after final suites. Original 39-table SHA256 and 507-file SHA256 match the initial hashes above. Six added tables empty. Existing image English field empty. Expected migration metadata and permissions are separate. Eight active roots, 44 parents, 39 published, five archived, no drafts or selling-enabled items, 27 variants and 45 image rows. #303 AWIM-REAL-PRANCE-MUG921K published disabled preview with one image. #305 absent. Orders/items/reservations/history/attempts/mock receipts remain 17/18/18/41/16/13. Audit SHA1 d10 3afeb68b6b50a4162d8afcde5c370b4734af1b24, d7 85873d460af53f9d89217fafd2b0bf9877d46e95, d8 and d9 a0e35db0cd510da3e70442f30c711dd2bc157459. Next 6.8 documentation for owner review.

## 6.8 owner review

6.7 checkpoint 1ff82abb3bd8c3a0c2b42d9f7ed1d452950aed7c. Acceptance matrix, workflow guide and project document addenda prepared for owner review and deliberately unstaged. No next implementation stage authorized. Next action is owner review of the consolidated checklist in phase-6-operational-guide.md. Any final closure commit needs explicit approval.

### Commit manifests

Generated from actual Git history in chronological order. M means modified and A means added.

#### e0c56ce2e6caea7f025a8d2665952301db59db8d

Implement controlled archive restoration and unified AWIM product lifecycle management


- M apps/accounts/admin.py
- M apps/catalog/admin.py
- A apps/catalog/lifecycle.py
- A apps/catalog/migrations/0009_product_restore_permission.py
- M apps/catalog/models.py
- M apps/catalog/services.py
- A docs/awim/phase-6-execution.md
- M docs/awim/phase-6.md
- M docs/decisions.md
- M locale/fa/LC_MESSAGES/django.mo
- M locale/fa/LC_MESSAGES/django.po
- M static/catalog/admin.css
- A templates/admin/base_site.html
- M templates/admin/catalog/archive.html
- M templates/admin/catalog/product/change_form.html
- M templates/admin/catalog/product/readiness.html
- M tests/browser/test_controlled.py
- M tests/test_catalog.py
- M tests/test_catalog_product_admin.py
- M tests/test_payments.py
- A tests/test_product_lifecycle.py
#### f5666d1089e9e390b56936e3f065e8cb253ccc14

Implement AWIM catalog duplication, private previews, configurable departments and bilingual media management


- M apps/catalog/admin.py
- A apps/catalog/authoring.py
- A apps/catalog/bilingual.py
- A apps/catalog/copies.py
- M apps/catalog/department_stories.py
- M apps/catalog/departments.py
- A apps/catalog/management/commands/catalog_media.py
- A apps/catalog/migrations/0010_department_presentation.py
- A apps/catalog/migrations/0011_english_image_text.py
- M apps/catalog/models.py
- A apps/catalog/renditions.py
- M apps/catalog/templatetags/storefront.py
- M apps/catalog/views.py
- M docs/awim/phase-6-execution.md
- A docs/awim/phase-6-master-remaining.md
- M locale/fa/LC_MESSAGES/django.mo
- M locale/fa/LC_MESSAGES/django.po
- M scripts/verification/fingerprint.py
- M static/storefront/store.js
- A templates/admin/catalog/duplicate.html
- M templates/admin/catalog/product/change_form.html
- M templates/base.html
- M templates/catalog/compare.html
- M templates/catalog/detail.html
- M templates/catalog/quick_panel.html
- M templates/components/awim_department_story.html
- M templates/components/product_card.html
- M templates/components/product_gallery.html
- M templates/home.html
- M templates/shopping/cart_summary.html
- M templates/shopping/row.html
- M tests/browser/test_controlled.py
- A tests/test_catalog_authoring.py
- M tests/test_catalog_product_admin.py
- M tests/test_orders.py
- A tests/test_presentations.py
- M tests/test_reviews.py
#### 41d431b34d064c33b64088dbea199ef484c82c67

Record atomic AWIM inventory movements and regular price changes


- M apps/catalog/admin.py
- A apps/catalog/ledger.py
- A apps/catalog/migrations/0012_commercial_history.py
- M apps/catalog/models.py
- M apps/catalog/services.py
- M apps/payments/services.py
- M docs/awim/phase-6-execution.md
- M locale/fa/LC_MESSAGES/django.mo
- M locale/fa/LC_MESSAGES/django.po
- M tests/test_catalog_product_admin.py
- A tests/test_commercial_history.py
- M tests/test_orders.py
- M tests/test_payments.py
- M tests/test_reviews.py
#### 53d5c6d0907f6e3689c69ddf7dcab389cde6edd0

Add controlled AWIM CSV catalog imports, exports and confirmed bulk updates


- M apps/catalog/admin.py
- A apps/catalog/csv_admin.py
- A apps/catalog/portability.py
- A docs/awim/catalog-csv.md
- M docs/awim/phase-6-execution.md
- M locale/fa/LC_MESSAGES/django.mo
- M locale/fa/LC_MESSAGES/django.po
- A templates/admin/catalog/csv.html
- A templates/admin/catalog/product/change_list.html
- A tests/test_portability.py
#### b35d6019d43f48606929053aa380b95f3cecee2b

Add AWIM operations reporting, guarded order reviews and simulated event history


- A apps/notifications/orders.py
- A apps/orders/migrations/0005_operational_event.py
- M apps/orders/models.py
- A apps/orders/operations.py
- M apps/orders/services.py
- M apps/payments/services.py
- M config/urls.py
- M docs/awim/phase-6-execution.md
- M locale/fa/LC_MESSAGES/django.mo
- M locale/fa/LC_MESSAGES/django.po
- M templates/admin/base_site.html
- A templates/admin/orders/desk.html
- A templates/admin/orders/operations.html
- A templates/admin/orders/order/change_form.html
- M tests/browser/test_controlled.py
- A tests/test_operations.py
- M tests/test_orders.py
- M tests/test_reviews.py
#### ee79966479c768adc3d718bb6f5b5e28a01b81ad

Manage AWIM store settings, policy revisions, suspension and product redirects


- M apps/catalog/admin.py
- M apps/catalog/seo.py
- M apps/catalog/templatetags/storefront.py
- M apps/catalog/views.py
- M apps/orders/services.py
- M apps/payments/services.py
- A apps/store/__init__.py
- A apps/store/admin.py
- A apps/store/apps.py
- A apps/store/migrations/0001_initial.py
- A apps/store/migrations/__init__.py
- A apps/store/models.py
- A apps/store/services.py
- M config/settings/base.py
- M docs/awim/phase-6-execution.md
- M locale/fa/LC_MESSAGES/django.mo
- M locale/fa/LC_MESSAGES/django.po
- M templates/base.html
- M templates/catalog/info.html
- A tests/test_store_settings.py
#### 1ff82abb3bd8c3a0c2b42d9f7ed1d452950aed7c

Verify AWIM Phase 6 workflows and improve catalog performance and operational usability


- M apps/catalog/admin.py
- M apps/catalog/authoring.py
- M apps/catalog/listing.py
- M apps/catalog/portability.py
- M docs/awim/phase-6-execution.md
- A docs/awim/phase-6-performance.md
- A docs/awim/phase-6-security.md
- A scripts/verification/phase6_performance.py
- A static/catalog/operations.css
- M templates/admin/catalog/csv.html
- M templates/admin/orders/desk.html
- M templates/admin/orders/operations.html
- M templates/catalog/detail.html
- M tests/browser/test_controlled.py
- M tests/test_portability.py

## Final Phase 6.8 owner acceptance and closure verification

The earlier pending-review state is historical. The owner reported 42/42 PASS in eight groups, with no feedback or functional corrections. The [acceptance record](phase-6-acceptance.md) lists every check and the master scope dispositions. No general manual environment or resulting catalog changes were specified. The accepted historical regression remains 568 PostgreSQL in 81.12 s, 90 Chrome in 155.94 s and 5 JavaScript in 63.32 ms, totaling 663 successful executions with no failures, skips or deselections. No regression suite rerun was necessary for documentation-only closure.

Verified the repository and origin, branch feature/v2-motion-marketplace, seven direct-parent checkpoints listed above ending at 1ff82abb3bd8c3a0c2b42d9f7ed1d452950aed7c, initially empty index and expected nine modified documents, two new documents and four historical audits. No uncommitted executable changes. The full closure hash must be read from Git after committing.

Read-only repeatable-read inspection on green_jewelry, PostgreSQL 17 cluster 7714222304223326245, found the same original 39-table projection SHA256 2fe439c8570b83268e23c6797375265bc3028e2820ce7572f9bf9922f5b20230 and 507 media paths and bytes SHA256 99f5b5832cbcb0a4d7bbbee498b420e90bb3b293fe1aa536c2157f6bdf9f477e. An initial trigger lookup had a quoting error. The corrected parameterized read passed. All four untracked audit hashes matched the 6.7 record.

Eight active root categories use default presentations. Of 44 products, 39 are published, five archived, zero drafts and zero selling-enabled. There are 27 variants, 45 image records, 52 physical units and regular prices from 282,900 to 63,000,000 Toman in development data. #303 AWIM-REAL-PRANCE-MUG921K remains a published selling-disabled development preview with one image in هدایا و سبک زندگی. #305 remains absent. Orders 17, items 18, reservations 18, history rows 41, payment attempts 16 and mock receipts 13. The six latest Admin entries concern #303 and align with the earlier lifecycle review. No subsequent business-record changes attributable to manual checks were identified. No unexplained differences or remediation.

Catalog 0010, 0011, 0012, orders 0005 and store 0001 remain applied. The six added tables for presentations, commercial changes, operational events, settings, former slugs and policy revisions are empty. English image alt text remains blank. Migration metadata and permission additions are separate from business data. No model column discrepancies, PostgreSQL history guard present. No migrations applied during closure.

Fresh lightweight checks passed with docker compose ps, uv lock --check, npm ci --dry-run --offline --ignore-scripts --no-audit, uv run --locked manage.py check, makemigrations --check --dry-run, migrate --check, showmigrations, Ruff check and format verification, msgfmt --check and binary comparisons of both Persian catalogs, and git diff --check. No dependency manifest or lock changes. No pending migrations. Next stage is separately authorized Phase 7 planning under the [deployment runbook](../deployment-runbook.md). No live provider, deployment or production acceptance is implied.
