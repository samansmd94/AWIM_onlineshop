# Phase 3.1 verification and acceptance

Phase 3 and Phase 3.1 await final owner acceptance. The owner reported 51 of
64 Phase 3 browser checks passed. The other 13 were failed or unverified.
The read-only inventory recorded before Phase 3.1 was 102 products (100 demos),
eight categories, three attributes and 136 image records.

## Product-centered administration

The former workflow split product configuration across model screens. The
Persian Django admin now groups publication and selling, price and inventory,
specifications and variations, images and discounts on the product page.
The catalog navigation shows products, categories, and attributes with their
values. The featured flag retains its values for Phase 4 merchandising and is
hidden on the normal edit form. Special offers derive from effective discounts.

The product save runs in a transaction. Publication validates the completed
configuration after related formsets save. The sale flag defaults to enabled
and an explicit disabled value remains independent of publication. A published
item stays visible with zero stock or selling disabled. A draft can be
incomplete. Archival requires confirmation and retains records and codes.

A simple product's price, stock and threshold are written to its default
variant. An unpriced draft can reserve its code, which transfers to the default
variant at creation. Variable products have a parent code and separate
variant codes. Use the dependent attribute/value picker or the native
multiple-select fallback. Save new variants before targeting them with images
or discounts. Existing variant codes and combinations are immutable in admin.

Blank discount targets apply product-wide, including later variants. Fixed
discounts must be below current target prices when saved. The price service
ignores an invalid effective reduction after subsequent price changes.
Promotion windows are inclusive at start and exclusive at end. The lowest
valid effective price wins without stacking, with half-up percentage rounding.
The admin uses the same service to show Persian prices, with a red struck-out
original and green effective price when a discount applies.

Image removal requires confirmation. The transaction rejects loss of the only
published cover unless the same save supplies a replacement or changes the
product to an unpublished state. Image targets are scoped to the product.
Invalid replacement input preserves the old reference. Storage files remain
after removal or replacement. A successful upload followed by a database
rollback can leave an orphan. Physical cleanup requires a separate
reference-aware process. Inline add-more and previews rely on admin JavaScript.
The native initial form rows and value selector support ordinary submission.
A post-save validation error rolls back database changes and may require
reselecting uploads.

## Migration and source review

Catalog 0002 adds a nullable unique parent code, a sale flag defaulting to true,
and a PostgreSQL sequence starting at 101. Backfill processes products in
primary-key order, skips existing variant codes, and leaves simple products
with existing variant codes unchanged. Existing prices, stock, discounts,
categories, publication states and image references remain in place.
Catalog 0001 SHA-1 remains de1c6106d8535a9b230a3ca8f6c2e99c3ffc0d28.

Product admin and the demo loader call assign_parent_sku. Simple default
creation, inline variable creation, direct variant admin and demo variant
creation call save_variant. Both services use the same normalized allocator,
which serializes cross-table claims with a PostgreSQL transaction advisory
lock and allocates new GJ-000101-style codes using the sequence. Field
uniqueness constraints guard the individual tables. Direct ORM writes,
bulk imports and raw SQL can bypass the cross-table rule, so integrations
must use the services. No supported UI or loader bypass was found.

## Coverage by requirement

| Area | Automated assertions | Remaining acceptance |
|---|---|---|
| Hierarchy and visibility | Admin rejects self-parent and descendant-parent POSTs with Persian errors. Duplicate slugs fail, inactive ancestors exclude public results, zero stock remains visible, and published sale-disabled products cannot be purchased. | Repeat hierarchy edits in the browser. |
| Product and variants | One POST creates a priced simple variant, stock, cover and discount before publication. Two variation rows retain independent prices and quantities. A repeated combination or unconfigured attribute rolls back. | Exercise dependent selection, removal, keyboard interaction and fallback. |
| SKU and migration | Manual SKU normalizes Persian digits and rejects duplicates. Existing SKU survives product edits. Concurrent parent and variant allocation yields distinct codes. Migrating representative legacy rows preserves code, price, stock and image path and skips an occupied sequence code. | Compare owner rows after migration. Raw writes are outside the shared allocator. |
| Publication and sale | Incomplete publication fails, moving to draft hides the product, and only confirmed archival changes its state. A sale-disabled product remains visible. | Verify the default checked control and unchanged disabled state in browser. |
| Stock and pricing | Low-stock boundary and competing decrements preserve nonnegative inventory. Pricing asserts half-up rounding, schedule boundaries, scoped discount precedence, invalid fixed-discount fallback and offer query agreement. Integrated discounts resolve to 80 and 90 Toman. HTML asserts Persian prices and discount classes. | Confirm rendered colors and strikethrough. |
| Images and storage | Content, dimensions, format and byte limits are tested. Cross-product targets and unconfirmed removals fail. Sole-cover removal rolls back, combined cover swap preserves old storage and gallery order, and invalid replacement retains the old reference. Injected demo storage failure rolls back records. | Check local preview and file-input behavior. |
| Admin and demos | Only three catalog menu entries appear. Storefront superuser identity cannot open admin. Existing demo tests cover 100 published parents, approved category distribution, 69 simple and 31 variable products, image existence, idempotency, preserved edits, collisions and production refusal. | Confirm separate admin/customer sessions and inspect representative demo records. |

## Current verification

The recovered session confirmed the source and migration files were present.
The Phase 3.1 verification guide had not been saved. The fresh isolated
PostgreSQL run passed **101 tests in 4.80 seconds**. The prior run passed 101
in 4.94 seconds. The development migration plan lists only catalog 0002.
Django system checks, migration consistency, Ruff lint and formatting
(64 files), offline lock verification, Tailwind and font build, JavaScript
syntax, Git whitespace and Compose configuration passed. Docker socket
inspection was denied. Interactive browser acceptance is pending. No
development records were migrated, seeded or edited.

## Owner acceptance

From the repository root with Docker Desktop running, back up the development
database and confirm that the backup can be listed before migrating.

```sh
umask 077
backup=$(mktemp /tmp/green-jewelry-phase31.XXXXXXXX)
docker compose exec -T db sh -c 'pg_dump -U "$POSTGRES_USER" -d "$POSTGRES_DB" -Fc' > "$backup" &&
  test -s "$backup" &&
  docker compose exec -T db pg_restore --list < "$backup"
```

```sh
uv run --locked python manage.py migrate --plan
uv run --locked python manage.py migrate
uv run --locked python manage.py showmigrations catalog
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked pytest -q
uv run --locked python manage.py load_demo_catalog --dry-run
npm run build
uv run --locked python manage.py runserver
```

1. Check the three catalog entries, inline attribute values, and rejection of
   self-parent and circular categories.
2. Create and publish a simple product with price, stock, cover and discount.
   Search by shared code. Check price styling, then disable sales and return
   the product to draft. Cancel an archive attempt and confirm one separately.
3. Create two variants, replace or remove a value and try a duplicate
   combination. Save before assigning a variant image and scoped discount.
4. Replace a published cover and reorder gallery images. Try invalid upload,
   unconfirmed removal and removal without replacement.
5. Spot-check legacy product codes, images, discounts and demo records.
   Confirm that the dry run has no duplicate work. Verify independent
   password-admin and storefront OTP access.

## Phase 3.2

The single assigned category is authoritative; legacy extra relationships are retained. Product kind derives from variation configuration, with existing SKU conversions guarded. The refined Persian administration and its verification are recorded in [Phase 3.2 verification](phase-3.2-verification.md). Phase 3 awaits final owner acceptance.

## Phase 3.3

The parent SKU is editable through the locked shared-namespace allocator; simple products share their default variant SKU and variable parent edits preserve variant SKUs. The consolidated variation editor infers dimensions from validated combinations, with pricing and inventory in a separate synchronized section. Existing descriptive specifications remain read-only, and new inline discounts are product-wide while legacy targeted discounts remain unchanged. No new migration or dependency is needed. See [Phase 3.3 verification](phase-3.3-verification.md) for actual checks, limitations and owner acceptance. Phase 3 remains open; Phase 4 is not authorized.
