# Phase 3.2 verification

The owner verified Phase 3.1 with 101 tests in 4.75 seconds, applied catalog
0001 and 0002, created a private backup (109 KB, 237 entries), and reported
51/62 browser checks passed. The remaining 11 were failed or unverified.
The read-only recovery inventory found 103 products, eight categories,
three attributes, 137 images, 134 variants and three additional-category
relationships across three products. Three drafts had images without covers.

## Corrections

The existing explicit-cover publication test passed before edits. The precise
historical failed submission was unavailable. A shared gallery upload without
a designated cover reproduces the publication requirement failure and explains
why a draft can have images but no cover thumbnail. New shared uploads now
automatically designate the first image if there is no cover or removal in
progress. Draft list previews can use a shared gallery image. An intentional
published cover removal still requires replacement or unpublication.
Publication errors identify title, slug, active category or cover separately.
Post-save validation rolls back the transaction and rebinds the submitted
form with errors; select files again after errors. Storage writes may leave
orphans after rollback. Existing stored files are retained.

The admin exposes one category, no editable type or featured checkbox, and
three catalog navigation entries (محصولات، دسته‌بندی‌ها، ویژگی‌ها).
The primary category foreign key remains authoritative for selectors including
descendants. Legacy additional relationships are preserved without new writes
from normal product admin. Deletion of those relationships is a separate
owner decision. Duplicate display names are permitted; category parent choices
exclude the category and descendants and server validation rejects tampering.

Product kind derives from configured variation attributes, including a single
combination. A draft with no variants can change configuration in either
direction without losing its reserved code. Once a SKU exists, changing the
variation configuration is blocked with explanatory Persian help; converting
existing SKU combinations requires a separately designed explicit conversion
workflow to preserve identifiers, prices, stock, discount and image references.
Existing combination values remain immutable. No automatic destructive
conversion is performed.

Variation rows use attribute and value dropdowns and a selected-pair list,
with replacement and removal before save. The server validates configured
attributes, duplicate values and unique combinations. Native multiple select
remains available without JS. New inline rows initialize their own picker.
Simple price and stock fields hide and disable when options are selected.
Image and variation editors use stacked rows. Images display role and preview,
and new image and discount rows are added on demand. The native no-script
links reload the form with an additional row after current edits have been
saved. Unsaved variants must be saved before assigning image or discount
targets.

Publication is independent of stock and selling permission. Published
zero-stock products display ناموجود; disabled selling displays فروش غیرفعال.
The public selector has an optional available filter alongside the raw
in_stock filter. Catalog eligibility still enforces publication, category,
sale permission and active SKU with sufficient stock. Featured metadata
remains internal for later merchandising, while special offers derive from
effective discounts.

## Migration and verification

Migration 0003_attribute_menu_label changes Django model metadata only.
Both previously applied migrations retain their recorded SHA-1 checksums.
No business data migration or new dependency was introduced. The managed
PostgreSQL suite passed 107 tests in 5.59 seconds in a uniquely named test
database. Six new cases check retained values after missing-cover rejection,
automatic cover assignment and list thumbnail URL, single-combination variable
publication, hidden type/featured fields and legacy category preservation,
draft type transitions and existing SKU protection, empty inline management
forms and catalog navigation. Existing 101 tests remain, including concurrency,
pricing, image safety, discount precedence and session isolation checks.

The isolated in-app browser verified the dashboard entries, actual product
form, checked selling default, filtered color and size value lists, selected
pairs, dynamic second variation, image and discount additions, and a real
variable draft submission with a generated parent SKU. At 375, 768 and 1440
pixels, page scroll widths matched viewport widths and image section scroll
widths matched its client widths (345, 429, 1061 respectively). The upload
chooser lost its browser session before completing a real upload, so live
publication, preview, replacement, rendered thumbnails and keyboard-only
operation remain for owner acceptance. HTTP regression tests verify upload
publication and thumbnail rendering. No browser checks used owner records.

Django checks, migration consistency and plan, Ruff lint and formatting,
offline lock verification, Tailwind build, JS syntax, whitespace and Compose
config passed. Docker socket access denied. Development migration and data
were untouched.

## Owner acceptance

Back up the database privately using the prior Phase 3.1 documented command.
Run uv sync --locked, migrate --plan, migrate, showmigrations catalog,
makemigrations --check --dry-run, pytest -v, ruff check ., ruff format --check .,
uv lock --check, npm run build and runserver through the locked project
environment. The migration plan should only contain catalog 0003.

Check simple and one-combination variable publication with real uploads,
missing-cover errors and preserved fields, thumbnail rendering and replacement.
Test the three menu labels, category parent exclusion, hidden type and featured
controls, single category, draft transitions and existing SKU transition guard.
Test keyboard selection, pair replacement/removal, dynamic rows, and viewport
widths 375/768/1440. Add and edit multiple discounts and images; verify cover
replacement, confirmed removal, price colors, stock and sale-disabled labels.
Verify 100 demo products and existing manually created records remain intact.
Do not reload demo data in write mode. Phase 3 awaits final acceptance.

## Phase 3.3

The parent SKU is editable through the locked shared-namespace allocator; simple products share their default variant SKU and variable parent edits preserve variant SKUs. The consolidated variation editor infers dimensions from validated combinations, with pricing and inventory in a separate synchronized section. Existing descriptive specifications remain read-only, and new inline discounts are product-wide while legacy targeted discounts remain unchanged. No new migration or dependency is needed. See [Phase 3.3 verification](phase-3.3-verification.md) for actual checks, limitations and owner acceptance. Phase 3 remains open; Phase 4 is not authorized.
