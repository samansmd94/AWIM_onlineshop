# Phase 3.4 — Final catalog administration corrections

Status: awaiting owner acceptance; Phase 4 not authorized.

## Recovery and implementation
Main at 48dcdce, writable actual repository, empty index. Initial interrupted implementation recovered; second batch was not saved. The owner baseline was 109 tests, then 110 passed before disconnection. Initial Ruff baseline 67 files agrees with owner report. Product deletion was disabled by ProtectedAdmin; ordinary complete products also have protected owned variant/discount relations. Explicit locked deletion now removes exclusively owned image records, discounts, variants and cascading specifications/relationships, preserving physical files and shared categories/attributes. External reverse relations and cross-product targets block deletion. Product and applicable child deletion permissions required; Django admin wrapper provides CSRF; GET/cancel never mutates, confirmed POST only. No bulk deletion. Future order/financial models must retain protected references and deletion tests. Archive remains separate.

Descriptive values use existing Specification relations, one value per attribute, validated IDs, presence marker to preserve omitted legacy submissions. Editable dependent picker displayed within variation section, no sellable variant generated. Existing variations retain activation/position; new rows append automatically. Six enhanced sections retained; native multiselect fallback. Django Persian catalog has empty singular/plural validation-summary translations; product-owned template supplies both. Existing simple product with new variant triggers intentional conversion guard. Ordinary variable edit with omitted disabled values passed even before correction; historical browser error not conclusively reproduced. Both simple and variable ordinary edits passed live after recovery.

Explicit draft-only correction page requires product and variant change permissions, confirmation, product-scoped variant selection, unique combination and consistent dimensions. One-variant type conversion preserves variant PK, SKU, price, stock, activation, position, image and discount links. Simple-to-variable allocates independent parent SKU; variable-to-simple retires parent SKU. Multi-variant conversion rejected; correction within existing dimensions supported. Migration 0004 adds RetiredSKU only: permanent reservation on rename, conversion and product deletion under existing advisory lock, checked by manual and automatic allocator. No existing rows rewritten. Previously retired historical codes cannot be reconstructed from current records; direct unsupported database writes may bypass service protections. Do not run owner server with new code until migration is approved and applied locally.

## Evidence
Full isolated PostgreSQL suite 116 passed in 6.63s; all 110 recovered tests retained. Six added cases: complete simple/variable deletion (parameterized), descriptive add/replace/remove and inactive preservation, conversion/retirement, permission/CSRF/cross-product/rollback rejection, existing variable addition/automatic ordering and unsafe conversion. Existing migration test restores latest migration after historical assertions. All existing concurrency, image, publication, discount and authentication tests passed. Django checks, migration consistency, Ruff lint/format (67), uv lock, Tailwind/font, JS syntax, Git whitespace, Compose config and demo dry run passed. Plan has only catalog.0004_retiredsku; not applied to owner DB.

Live isolated browser: simple and variable ordinary edits, descriptive add/replace/remove and immediate list, variation addition and two price cards (200/8, 300/6), deletion confirmation/cancel/confirmed complete simple deletion, Persian singular validation summary. Widths 375/768/1440 matched document widths. Exact variation add label was corrected after interaction, not retested live. Conversion, variable deletion, archive, plural summary, actual upload/publication/replacement/thumbnail, keyboard and no-JS browser checks remain unverified (HTTP/service tests cover several).

Original SHA-256 fingerprint recovered from /tmp/gj34-before.txt. At reconnection Product and Discount hashes already differed from original; cause cannot be determined from hashes alone. All other table and target hashes matched. Final snapshot matched reconnection hashes for every table and target; no owner mutations performed during recovery. Counts 103 products, 8 categories, 3 attributes, 9 values, 137 images, 134 variants, 72 variant values, 36 variation attributes, 107 specs, 78 discounts, 3 additional-category relationships. All 137 media references exist. Demo dry-run 100 existing, 0 new/skipped/conflicts. Existing migration hashes unchanged. Owner should review intervening product/discount edits; historical full equality cannot be certified.

## Owner acceptance
Use an approved private backup before applying the new migration. No demo write-mode run.
```sh
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked python manage.py migrate --plan
uv run --locked pytest -v
uv run --locked ruff check .
uv run --locked ruff format --check .
uv lock --check
npm run build
node --check static/catalog/admin.js
git --no-pager diff --check
docker compose config --quiet
uv run --locked python manage.py load_demo_catalog --dry-run
# Owner only, after backup:
uv run --locked python manage.py migrate
uv run --locked python manage.py runserver
```
- Edit ordinary existing simple and variable products; verify prices, stock and SKU preserved.
- Add, replace and remove descriptive values; verify no extra variants.
- Add a sellable variation and verify pricing card, absence of ordering/activation controls.
- Draft-only conversion: select exact retained variant, confirm; verify SKU/stock/links, reject duplicates and ambiguous conversion.
- Use disposable products only to confirm deletion/cancel and archive independently; verify physical files remain.
- Verify Persian errors, upload/publication, list thumbnail, cover replacement, responsive and keyboard/no-JS fallback.
- Review historical fingerprint discrepancy before final acceptance.

Combined commit suggestion: Implement catalog and Persian product administration refinements through Phase 3.4.

## Final presentation adjustment and closure preparation (2026-12-03)
Owner reports migration 0004 applied after a private 111 KB backup (241 archive entries), all four migrations applied, empty plan, initial retired registry empty, 116 PostgreSQL tests passed in 5.86s, Ruff 68 files, lock/build/JS/system/migration/whitespace/Compose checks passed and demo dry run 100 existing, zero new/skipped/conflicts. No local npm proxy warning. Owner expressed general satisfaction; submitted structured checklist remains 0/34 verified, not 34 passes.

Only ProductAdmin.list_display removed kind (نوع); the type filter, model, conversion, SKU, pricing, status, thumbnails, search and other columns remain. Added one focused changelist regression including both product types, exact remaining column order, type filtering and editing/conversion page access. Full isolated PostgreSQL suite: 117 passed in 5.88s. Current Ruff baseline and final both 68 files (previous 67 count was earlier session; exact historical discovery difference not established). Managed checks passed: system 0.223s, migration consistency 0.243s, plan 0.241s (empty), lint 0.062s, format 0.023s, lock 0.010s, build 0.395s, JS 0.044s, whitespace 0.016s, Compose config 0.289s, demo dry run 0.289s. Managed npm http-proxy warning nonblocking.

Live isolated browser: initial server expired and retry on error tab blocked; fresh tab with longer-lived fixture succeeded. Verified both simple and variable rows and exact remaining headers, type filter selects variable row only, variable editor opens, exact افزودن تنوع محصول label and conversion action visible. No new live mutation/upload/conversion tests; earlier browser results and remaining acceptance checks retain their original status.

Fresh pre/post database SHA-256 fingerprints of all catalog tables and discount targets match exactly, including retired registry; no owner data mutated. Counts: products 102, categories 8, attributes 3, values 9, images 137, variants 133, variant values 72, variation attributes 36, specifications 106, discounts 77, additional relationships 2, retired SKU 1, discount target relationships 1; missing media 0. Owner reported intervening deletion; no attempt to restore prior snapshot. Historical product/discount discrepancy remains unexplained. All four migration file hashes unchanged during this adjustment. No migrations or dependencies added. Repository has 42 candidates, none staged; ignored representative environment, backups, media, generated assets, dependency and cache paths confirmed. Phase 3 technical closure ready; formal owner acceptance and remaining browser items are pending. Phase 4 not authorized.
