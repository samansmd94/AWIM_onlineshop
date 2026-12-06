# Architecture

The approved architecture is a modular monolith. Django templates serve full pages and reusable HTMX fragments. Standard navigation and forms are available for critical actions. Configure separate development, testing, and production settings. PostgreSQL owns persistent data, sessions, and shared OTP counters. Redis and Celery are deferred.

| Boundary | Ownership and dependencies |
|---|---|
| core | Generic formatting and shared template infrastructure |
| pages | Homepage and information. Reads catalog and genuine sales summaries |
| accounts | User, OTP and profile. Addresses depend on shipping geography. OTP calls notifications |
| notifications | SMS adapter interface and implementations |
| catalog | Categories, collections, products, SKUs, images, pricing and stock |
| cart | Guest session cart and persistent customer cart using catalog SKUs |
| wishlist | Product favorites and saved SKU quantities using cart restore services |
| shipping | Geography and deterministic shipping quotes |
| orders | Checkout, snapshots, reservations, fulfillment, shipment and history |
| payments | Attempts and provider verification. Calls explicit order transitions |
| reviews | Delivered purchase eligibility and moderation, using orders and catalog |

Only accounts is a project app in Phase 1. The root route provides a small RTL foundation page, with shared header and footer. Django admin uses password authentication with the canonical domestic mobile identifier `09xxxxxxxxx`. The built-in admin has Persian branding, a Persian dashboard heading, and localized accounts and user labels. Product media will use Django's storage abstraction, with demo assets separate from uploaded media.

Phase 2 adds shipping geography and a development SMS adapter. Customer sign-in and account forms use ordinary Django requests and CSRF-protected POSTs. Staff continue to use Django admin password sign-in. Customer sign-in accepts active staff and superuser identities in a permissionless customer context. Inactive identities are excluded. Session creation and rotation use Django authentication. Phase 5 owns guest cart merging. Phase 6 checkout collects missing required customer and delivery information and reuses saved details.

## Phase 2.1 customer interface

Shared customer account and authentication layouts wrap reusable form fields, validation feedback, and action styles. The address form filters cities by province on the server. A same-origin endpoint enhances selection with JavaScript and a standard form submission reloads city choices when scripting is unavailable.

Django session selection runs before CSRF and authentication. The storefront principal provides an identity key and customer status with no staff privileges. Owner-scoped operations use the underlying identity explicitly. Django messages are session-backed, so storefront and admin feedback remain in their corresponding contexts.

## Phase 3 catalog

Catalog owns Category, Product, Variant, ProductImage, and Discount. Catalog services control publication, price resolution and locked inventory changes. Public selectors provide visibility, category, stock, featured, offer, search and SKU lookups for the later storefront. The development loader prepares sample products and original images without introducing orders or reviews.

## Phase 3.1

The catalog admin uses Django related formsets and one transaction that validates publication after related changes. Price and inventory remain owned by the SKU.

## Phase 3.2

The single assigned category is authoritative; legacy extra relationships are retained. Product kind derives from variation configuration, with existing SKU conversions guarded. The refined Persian administration and its verification are recorded in [Phase 3.2 verification](phase-3.2-verification.md). Phase 3 awaits final owner acceptance.

## Phase 3.3

The parent SKU is editable through the locked shared-namespace allocator; simple products share their default variant SKU and variable parent edits preserve variant SKUs. The consolidated variation editor infers dimensions from validated combinations, with pricing and inventory in a separate synchronized section. Existing descriptive specifications remain read-only, and new inline discounts are product-wide while legacy targeted discounts remain unchanged. No new migration or dependency is needed. See [Phase 3.3 verification](phase-3.3-verification.md) for actual checks, limitations and owner acceptance. Phase 3 remains open; Phase 4 is not authorized.

## Phase 3.4

Integrated descriptive attributes, controlled draft-only variation correction/conversion, and permission-checked transactional deletion of eligible catalog products preserve sellable identity and physical media. Additive catalog.0004 introduces durable retired SKU reservations; owner migration pending. See [Phase 3.4 verification](phase-3.4-verification.md) for results, historical fingerprint discrepancy, limitations and acceptance instructions. Phase 3 remains open.

## Phase 4

Phase 3 closed at b0889cf. Phase 4A approved; storefront SSR, discovery and detail implemented with existing catalog rules and shared sage/glass presentation. No cart/payment/review functionality or model changes. Managed 123 PostgreSQL tests passed. See [Phase 4 verification](phase-4-verification.md) for recovery, actual browser and preservation evidence, HTMX registry blocker and outstanding acceptance. Phase 4 remains open; Phase 5 not authorized.


Phase 4.1 refinement: editorial ivory/sage storefront, generated photographic category and hero assets, restrained glass navigation, local HTMX 2.0.8 build integration, and light sage footer. See docs/phase-4.1-verification.md for provenance, actual checks and outstanding owner acceptance. Phase 4 remains open.

## Phase 4 final closure preparation

Phase 4.2 uses reusable SSR gallery controls and shared primary links/native disclosures; variant and gallery state synchronize via lightweight JavaScript, with ordinary links and server-authoritative catalog rules preserved. See [final verification](phase-4.2-verification.md).

## Phase 5 shopping implementation

Shopping implementation is in progress: session guest cart, persistent customer cart, saved items and wishlist, with additive migrations and server-authoritative catalog pricing. See `docs/phase-5-design-specification.md` and `docs/phase-5-verification.md` for scope, evidence and outstanding acceptance. Phase 6 is not started.

Continuation: 145 isolated PostgreSQL tests passed; authenticated merge retry and feedback reinitialization implemented. Remaining acceptance and verification gaps are itemized in the Phase 5 verification report.

Phase 5.1: server-resolved automatic variation selection, serialized automatic cart quantities, variant-preserving cart links and shared editorial button styles. See docs/phase-5.1-verification.md for 163-test result, browser evidence and remaining acceptance gaps.

Phase 5.2: owner Phase 5.1 acceptance 29/29; automatic OTP submission with inline server errors and safe status reconciliation, shared logout button and modal focus management. See docs/phase-5.2-verification.md. Phase 5 remains open.

Phase 5.3: owner verification 51/51 across 5.1 and 5.2; compact logout relocated to hamburger, categories collapsed on menu opening. Final isolated suite 167 passed. See docs/phase-5.3-verification.md for exact evidence and limitations.

Phase 5 scope frozen; owner acceptance 65/65. Final technical continuation: 174 PostgreSQL and two Node coordination tests passed; HTMX transport ordering guard and failure feedback added. See docs/phase-5-final-verification.md for evidence and remaining closure blockers.

## Phase 5 formal technical acceptance — 2026-12-04

Phase 5 implementation and technical acceptance are complete; repository commit remains pending owner authorization. Phase 6 is not started. Earlier interim status and test failures above are historical evidence. Owner acceptance: Phase 5.1 29/29, Phase 5.2 22/22, Phase 5.3 14/14 (65/65 combined). All 16 controlled browser cases passed owner-locally in 17.14s, and all seven documented limitations were explicitly accepted. See [final verification](phase-5-final-verification.md) for evidence, limitations and final inventory.

Phase 6 recovery: initial checkout, shipping and reservation implementation saved; 179 PostgreSQL tests passed. Full Step 93 verification and owner acceptance remain pending. See docs/phase-6-verification.md. Phase 7 not started.

Phase 6 scope-freeze continuation: 202 PostgreSQL tests passed; remaining acceptance gaps recorded in docs/phase-6-verification.md. Phase 7 not started.

### Current Phase 6 status (Step 94.7.6)

Phase 6 implementation and automated verification complete; final technical
review, owner-development migration and manual acceptance pending. Earlier
interim status paragraphs are historical. Fresh PostgreSQL 242 passed
(32 concurrent and 68 order cases are overlapping selections); owner-local
Chrome 43 passed, responsive 80/80. Physical native-select keyboard acceptance
(0/25) and actual screen-reader checks remain mandatory. The current design,
requirements-to-evidence matrix, migration preparation and acceptance checklist
are in docs/phase-6-design-specification.md and docs/phase-6-verification.md.
No Phase 7 payment integration or owner-development migration has begun.

### Phase 7 final local acceptance (Step 100)

Phase 7 implementation and owner-local acceptance are complete; Git checkpoint
pending owner execution. Earlier interim statuses above are historical.
Both payment migrations were applied to the development database after
backup and restoration rehearsal, with preservation fingerprint matching
(owner-reported). Phase 8 awaits separate authorization.

The payment module uses durable attempts, server-authoritative verification,
atomic reservation consumption and exactly-once stock deduction, with
ambiguous or late payments held for reconciliation. Verified, safely finalized
orders alone qualify for paid fulfillment. Mock payments and the sandbox
adapter share the lifecycle; actual external sandbox verification remains
pending, network activation disabled and production mode prohibited.
Checkout includes a prerequisite-gated interactive RTL stepper and responsive
order history with owner-scoped search, filters and pagination.

Historical complete PostgreSQL regression: 295 passed; original browser
regression: 47 passed. Subsequent targeted PostgreSQL selections: 91 and 93
passed. Owner acceptance: visual 10/10, payment functional 16/16, navigation
and history 12/12. Final focused browser acceptance: 22/22 across the initial
21-pass run and corrected single-test rerun (3.24s), not a fresh full-suite run.
See [Phase 7 verification](phase-7-verification.md) for exact evidence, limitations and checkpoint inventory.

Phase 9 accessibility/performance deferrals remain in force; local acceptance
does not establish commercial payment or production deployment readiness.
