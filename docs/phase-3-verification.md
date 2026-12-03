# Phase 3 catalog verification

## Recovery and baseline

The recovered repository was on main at 48dcdce with an empty index and only
expected Phase 3 changes. The catalog models, migration, services, queries,
image processor, app registration, and Pillow lockfile survived. The Persian
admin files had not been saved. Recovery added those files, fixed an unapplied
catalog constraint name that collided with its table in PostgreSQL, and
completed the demo loader, integration tests, and documentation.

## Operating the catalog

In Persian Django admin, build the category hierarchy and define attributes and
their values. Create a draft product with one primary category, optional
additional categories, specifications, and its variation attributes. Save
before adding variants and images via the related record links on the product.
Each simple product has one SKU; a variable product can sell any subset of
combinations using one value per configured attribute. The product owns no
price or stock fields. Existing SKU identifiers and combinations are immutable
through admin. Select the completed draft on the product list and run the
publish action. Publication validates the already-saved configuration
inside a product lock. Zero stock is compatible with publication. Archival
requires confirmation, removes public visibility, and preserves records.

The inventory field on the SKU form sets quantity through the locked stock
service. Callers can also apply integer deltas. Stock of zero is unavailable;
positive stock at or below the threshold is low. A zero threshold disables
low-stock warnings. There is no inventory event history or reservation system.

Add JPEG, PNG or WebP data to the image admin. The server verifies content,
rejects animated and invalid images, caps input to 10 MiB, 25 million pixels
and a 10,000-pixel source edge, then applies orientation and produces a
metadata-stripped WebP up to 1,600 pixels on its longest edge. Upload names
are generated independently of the submitted filename. The cover is unique
and shared; a variant image takes precedence and falls back to the cover.
Published covers cannot be removed through normal admin. Old files are retained
on replacement or removal, since storage writes are not part of the database
transaction. A failed storage write does not replace the existing record. A
storage write followed by a failed database write can leave an orphan.
Development media is served only with DEBUG enabled.

## Verified demonstration catalog

The development-only loader uses stable demo identifiers and preserves existing
demo and unrelated records. A dry run performs no writes. Conflicting slugs and
unexpected demo identities are reported. Generated images use the project's
original geometric illustrations and carry a DEMO ILLUSTRATION label. No
external artwork or services are used. Staff uploads and demo files occupy
separate storage prefixes. The test exercised loading twice and cleanup after
an injected storage failure.

| Metric | Verified count |
|---|---:|
| Parent products | 100 |
| Simple / variable parents | 69 / 31 |
| Sellable variants | 131 |
| Attributes / values | 3 / 6 |
| Cover images | 100 |
| Shared gallery images beyond the cover | 22 |
| Variant images | 13 |
| Total image records | 135 |
| Products with currently applicable offers | 44 |
| Featured products | 20 |
| In stock / low stock / out of stock parents | 67 / 22 / 11 |

| Primary category | Count |
|---|---:|
| گردنبند | 20 |
| گوشواره | 20 |
| انگشتر | 15 |
| دستبند | 15 |
| پابند | 10 |
| ست و نیم‌ست | 10 |
| اکسسوری | 10 |

A parent is in stock when any active SKU exceeds its threshold, low when
stock exists only at or below thresholds, and out when no active SKU has stock.

## Local owner acceptance

From the repository root, when ready to apply the catalog locally:

```sh
uv sync --locked
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked python manage.py migrate --plan
uv run --locked python manage.py migrate
uv run --locked python manage.py load_demo_catalog --dry-run
uv run --locked python manage.py load_demo_catalog
uv run --locked python manage.py load_demo_catalog
uv run --locked pytest -q
uv run --locked ruff check .
uv run --locked ruff format --check .
npm run build
uv run --locked python manage.py runserver
```

- Sign in through admin's password flow and verify Persian catalog labels.
  Verify storefront OTP alone, including for a superuser identity, cannot open
  catalog admin. Verify profiles and addresses still work.
- Create a category and child category, then try a circular parent assignment.
  Create a simple draft and a variable draft. Add a dynamic attribute and
  values, change variant prices, confirm default SKU generation and manual
  normalization, and try a duplicate SKU and duplicate combination.
- Set and adjust inventory, then test normal, low and out-of-stock filters.
  Verify a published zero-stock item is publicly visible via the catalog query
  and unavailable to the purchase eligibility service.
- Add a cover and an ordered gallery image, then attach a variant image.
  Try an invalid upload and confirm the existing image is preserved. Verify
  product preview and variant fallback.
- Try publishing an incomplete draft, then publish the valid configuration.
  Configure percentage, fixed and scheduled discounts. Confirm the price
  preview and verify product and SKU search. Archive after confirmation.
- Check demo counts and gallery examples. Check that the second demo load
  reports no new records. Verify owner changes to an existing demo survive.

No public catalog pages are needed for this phase. Admin dates retain the
existing Django timezone and date widgets; dedicated Jalali admin widgets
were not added. The PostgreSQL catalog queries support pagination, and admin
prefetches variants, image metadata and promotion targets per product page.
Normalized substring search is a database expression and may need a search
index at a larger catalog size. Product admin uses separate related forms
instead of nested inline saves.

## Managed verification results

The interrupted baseline run passed 42 tests and hit 34 PostgreSQL setup
errors while loopback was refusing connections. After recovery, the database
was reachable. The full suite passed 92 tests in 3.82 seconds using a unique
PostgreSQL test database, including all 76 existing tests and 16 new catalog
tests. The 50 database-marked selections include the five concurrency tests
(four existing and one catalog case covering parallel SKU creation, stock
increases, and competing stock decreases). There were no skips or failures in
the final run. Django system and migration consistency checks, migration plan,
Ruff lint and formatting, offline uv lock verification, Tailwind and font
build, Compose configuration, and Git whitespace checks passed. Pillow 12.3.0
loaded under the existing Python environment and supported JPEG, PNG and WebP.
Docker daemon access was denied by the managed socket permission. No
JavaScript changed. Live browser acceptance was not run.

The development migration plan still listed catalog.0001_initial. PostgreSQL
tests applied it to their isolated database. The owner's development database
was not migrated or populated. The Git index stayed empty and HEAD stayed
at 48dcdce. Ignore probes covered the environment file, backup and patch
patterns, runtime media, caches, virtual environment, Node dependencies,
and generated static output. A targeted filename and credential signature
review found no unexpected commit candidates.

## Phase 3.1

The owner applied Phase 3 and reported 92 tests passed locally and 51 of 64 browser checks passed. See [Phase 3.1 verification](phase-3.1-verification.md) for updated workflows and final acceptance.

## Phase 3.2

The single assigned category is authoritative; legacy extra relationships are retained. Product kind derives from variation configuration, with existing SKU conversions guarded. The refined Persian administration and its verification are recorded in [Phase 3.2 verification](phase-3.2-verification.md). Phase 3 awaits final owner acceptance.

## Phase 3.3

The parent SKU is editable through the locked shared-namespace allocator; simple products share their default variant SKU and variable parent edits preserve variant SKUs. The consolidated variation editor infers dimensions from validated combinations, with pricing and inventory in a separate synchronized section. Existing descriptive specifications remain read-only, and new inline discounts are product-wide while legacy targeted discounts remain unchanged. No new migration or dependency is needed. See [Phase 3.3 verification](phase-3.3-verification.md) for actual checks, limitations and owner acceptance. Phase 3 remains open; Phase 4 is not authorized.

## Phase 3.4

Integrated descriptive attributes, controlled draft-only variation correction/conversion, and permission-checked transactional deletion of eligible catalog products preserve sellable identity and physical media. Additive catalog.0004 introduces durable retired SKU reservations; owner migration pending. See [Phase 3.4 verification](phase-3.4-verification.md) for results, historical fingerprint discrepancy, limitations and acceptance instructions. Phase 3 remains open.
