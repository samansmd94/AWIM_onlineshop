# Phase 3.3 — Product administration simplification

Status: implementation awaiting owner acceptance and combined Phase 3 commit. Phase 4 is not authorized.

## Baseline and preservation

Owner verified 107 PostgreSQL tests (5.20 s), 66 Ruff-managed files, all three catalog migrations applied, clean index, healthy PostgreSQL 17, 111 KB private backup (241 entries), demo dry run 100 existing/zero new/zero conflicts. Phase 3.2 manual checks: 10/60 passed, zero reported failures, 50 unverified. Earlier Phase 3 and 3.1 manual results remain historical (51/64 and 51/62).

Managed recovery: actual repository main at 48dcdce, direct write probe succeeded and was removed; index empty. Read-only inventory before and after: 103 products, 8 categories, 3 attributes, 137 images, 134 variants, 78 discounts, 2 targeted discounts, 3 legacy additional-category relationships. All 137 referenced media files exist. No development records changed and no migrations applied. Original migration SHA-1 values unchanged: 0001 de1c6106d8535a9b230a3ca8f6c2e99c3ffc0d28; 0002 b199e6c37353ba66c7de1c0475b89733cd0b22aa; 0003 7f766334602ac7e025b6f7262dcc78a2319cfc3a.

## Design and implementation

The old admin disabled existing parent codes, showed an independent options selector and specification editor, placed pricing inside variant inlines and exposed discount target selection. The revised parent form has six sections in the enhanced browser: product information, variation combinations, pricing/inventory, images, discounts, publication/selling. Existing descriptive specifications are read-only in product information and are not converted into dimensions. No specifications are deleted or edited. A future descriptive specification editor requires approval.

The original formset controls are moved (not cloned) into pricing cards linked to the originating variation DOM row. Before Django removes an unsaved inline the controls return to their original row, allowing Django to renumber all names and IDs together; they are then moved back. Newly selected pairs update the card heading without resetting price/stock. Existing combinations remain immutable to preserve SKU identity; adding combinations of the same dimensions is allowed. The native multiple-select remains the no-JavaScript fallback, with a link to add an inline. Without JS, related pricing fields remain together with their variation; no duplicate inputs are introduced. A draft with historical configured dimensions and no variants retains that configuration until a valid combination is submitted.

Server inference uses validated inline values. Each combination must contain exactly one value of each dimension; all submitted combinations must have the same dimensions. An existing sellable variant blocks implicit simple/variable conversion or modification of its dimensions. Existing values and SKU are retained, duplicate combinations rejected by locked service/database constraints, and the entire admin submission is atomic. Publication still validates the final saved related configuration. File reselection is required on validation errors; physical orphan cleanup remains deferred.

Parent SKU is editable and normalized uppercase ASCII; blank on existing product preserves its assigned identifier. The service uses the same PostgreSQL transaction advisory lock and sequence for new and edited codes, checking both tables. For a simple product with an internal default variant, only that variant's identifier changes atomically; for a variable parent, only reserved_sku changes, preserving all variant identities, relationships and codes. Primary keys remain relational identity. Category changes do not rename SKU. Archive does not rename identifiers. Direct unsupported SQL/ORM writes can bypass cross-table allocation checks; individual table uniqueness remains database-enforced.

New inline discounts apply to all eligible current and future variants; target field removed, legacy targeted discounts retain their M2M scope, indicated read-only. Existing price resolution and fixed discount validation remain server-side. Standalone registered internal admin permissions remain unchanged.

## Regression evidence

Managed PostgreSQL: 109 passed in 5.38 seconds. Existing 107 tests retained; two expectations intentionally changed: options-only draft configuration no longer changes kind, and posted target selection for new inline discount no longer creates targeted scope. The tests also verify unsafe conversion rejection and preserve existing targeted discount scope/effective prices. Two additional cases verify normalized simple SKU edit, cross-table conflict rollback, category change, blank preservation, legacy specification retention, and concurrent competing parent edits (exactly one succeeds). Existing tests cover inferred multi-variant price/stock association, duplicate and inconsistent dimensions, single-combination publication, simple publication with actual raster upload, automatic cover, invalid image/cross-product rejection, archive, independent admin/customer permission, concurrent allocation and inventory, migration preservation, and demo idempotency. See test_catalog_product_admin.py and test_catalog.py.

Managed verification: Django check, migration consistency (no changes), migration plan (empty), Ruff lint/format (66 files), uv lock, Tailwind/font build, JS syntax, Git whitespace and Compose configuration passed. npm reported a non-blocking unknown http-proxy config warning. Demo dry run 100 existing, zero new/skipped/conflicts. No new dependencies or migrations.

Live isolated PostgreSQL browser fixture: admin login, three-entry catalog navigation, six ordered sections, dependent options, compact action button rendered, only one visible selector, two distinct pricing cards (12345/7 and 54321/9), first-row removal retained second pair and correctly renumbered its fields, product-wide discount scope visible, variable draft saved with effective discount price, parent code edited successfully without changing variant code, duplicate variant code rejected with Persian error. Measured document width equals viewport at 375, 768, 1440 pixels; pricing and variation groups measured 345, 429, 1061 respectively. These measurements represent the observed form with variation and discount, not every possible gallery or validation state. Actual image upload/replacement, simple and variable publication, all keyboard/focus checks, and exhaustive browser acceptance remain unverified. HTTP tests do not substitute for browser acceptance.

## Owner verification

Run from repository root:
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
uv run --locked python manage.py runserver
```

No migration application or demo write-mode run is needed. Use disposable test products for manual acceptance:

- Check six sections, one category, no featured/type/options/specification editing controls, and exactly three catalog menu entries.
- Make a simple product: enter price, quantity and threshold once; upload real image, save published, confirm automatic cover, generated SKU and list thumbnail.
- Edit product SKU, try duplicate parent and variant SKUs, change category and confirm code remains stable, blank code preserves it.
- Make a variable product: add one then multiple combinations, select pairs, replace/remove values, confirm separate price/stock cards, remove first/middle unsaved row and check surviving values, change positions, save and reopen. Verify existing stored combinations cannot be silently modified.
- Try duplicate combinations, mismatched dimensions, invalid ID, publication without cover, invalid image replacement. Confirm submitted values and Persian errors; reselect upload as instructed.
- Verify existing descriptions/specifications and legacy targeted discounts remain unchanged; new discount product-wide, original red and effective green, scheduling and no stacking.
- Replace cover, verify thumbnail and gallery order; verify zero stock vs disabled selling separately; archive confirmation.
- At 375/768/1440 pixels inspect actual image cards and validation errors for overflow, keyboard tab/focus, native no-JS fallback.
- Confirm independent admin/customer authentication, existing records and media remain available.

Recommended combined commit after acceptance: `Implement Phase 3 catalog and simplify Persian product administration`.

## Phase 3.4

Integrated descriptive attributes, controlled draft-only variation correction/conversion, and permission-checked transactional deletion of eligible catalog products preserve sellable identity and physical media. Additive catalog.0004 introduces durable retired SKU reservations; owner migration pending. See [Phase 3.4 verification](phase-3.4-verification.md) for results, historical fingerprint discrepancy, limitations and acceptance instructions. Phase 3 remains open.
