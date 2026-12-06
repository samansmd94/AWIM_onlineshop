# Requirements

Green Jewelry (گرین جولری) is a Persian RTL single-vendor fashion jewelry shop for Iran. The MVP supports 100 distinct local demo products, simple and variable SKUs, offers, normalized search and filters, responsive listings of 20 products, product galleries, guest cart, OTP-only customer access, delivery addresses, checkout and simulated payment, order history, favorites, saved items, and moderated verified reviews. Staff use Django admin with password authentication.

All customer-facing and administration-facing interface text must be in Persian unless the owner explicitly approves an exception. This includes application and model labels, form labels, validation messages, navigation, buttons, notifications, and status descriptions. Keep internal Python and database identifiers, technical documentation, and developer-facing code in English.

Use Persian digits and Jalali dates for display, timezone-aware timestamps, and fixed integer Toman values. Reserve inventory for 20 minutes by default. City rules override province rules. Free-shipping thresholds use discounted merchandise subtotal. Block checkout if no rule applies. A delivered purchase enables one 1–5 star review per customer per product. Publish and aggregate approved reviews only.

Store Iranian mobile numbers as unique 11-character ASCII strings in domestic form `09xxxxxxxxx` (`^09[0-9]{9}$`, for example `09123456789`). Reuse the accounts mobile normalizer for account and Phase 2 authentication input. Convert to international format only at an SMS provider boundary when required.

OTP defaults are five digits, 120 seconds of validity, a 60-second cooldown for recent unconsumed challenges across sessions, five sends per mobile per hour, 20 per network key per hour, five attempts per challenge, and 10 failed verifies per mobile per hour across challenges. Limits and reservation duration are configurable. Resending preserves accumulated failures. Successful verification permits immediate reauthentication after logout within the cumulative limits. Console SMS and mock payments are development only.

Use selective glassmorphism with graceful fallback, self-hosted fonts and icons, accessible navigation and forms, and explicit Phase 4 visual approval. Legal and contact content requires owner approval before launch. Production requires real SMS, verified Zarinpal configuration, approved policies, verified geographic coverage, and deployment security review.

Customers may browse and shop with an incomplete profile. After OTP verification the storefront honors a validated storefront destination or returns home. Profile details are optional from the account dashboard. Phase 6 must collect missing customer and delivery details when checkout starts from the cart, before order confirmation and payment-provider redirection, and reuse saved profile and address information where appropriate.

Staff and superuser identities may use OTP in the storefront as ordinary customers. The administrator context requires a separate password login. The contexts have isolated server-side sessions, cookies, CSRF secrets, login rotation, and logout. Inactive users are ineligible in both contexts. Address forms require an active province and an active city belonging to that province.

## Phase 3 catalog

Phase 3 supports one primary and optional additional categories, SKU-level fixed Toman pricing and inventory, percentage and fixed Toman promotions with scheduling, visible out-of-stock products, cover/gallery and variant images, dynamic attributes, automatic or manually supplied SKU identifiers, archival, and per-SKU low-stock thresholds. The development catalog contains 100 parent products across the seven approved primary categories.

## Phase 3.1

Phase 3.1 adds parent product administration, independent selling controls, a shared logical SKU for simple products, and integrated pricing, inventory, variations, images and discounts.

## Phase 3.2

The single assigned category is authoritative; legacy extra relationships are retained. Product kind derives from variation configuration, with existing SKU conversions guarded. The refined Persian administration and its verification are recorded in [Phase 3.2 verification](phase-3.2-verification.md). Phase 3 awaits final owner acceptance.

## Phase 3.3

The parent SKU is editable through the locked shared-namespace allocator; simple products share their default variant SKU and variable parent edits preserve variant SKUs. The consolidated variation editor infers dimensions from validated combinations, with pricing and inventory in a separate synchronized section. Existing descriptive specifications remain read-only, and new inline discounts are product-wide while legacy targeted discounts remain unchanged. No new migration or dependency is needed. See [Phase 3.3 verification](phase-3.3-verification.md) for actual checks, limitations and owner acceptance. Phase 3 remains open; Phase 4 is not authorized.

## Phase 3.4

Integrated descriptive attributes, controlled draft-only variation correction/conversion, and permission-checked transactional deletion of eligible catalog products preserve sellable identity and physical media. Additive catalog.0004 introduces durable retired SKU reservations; owner migration pending. See [Phase 3.4 verification](phase-3.4-verification.md) for results, historical fingerprint discrepancy, limitations and acceptance instructions. Phase 3 remains open.

### Final Phase 3.4 closure preparation

The product changelist omits the type column only; internal type and filtering remain. Owner applied catalog.0004 and verified 116 tests; final managed run passed 117 PostgreSQL tests and all technical checks. See [verification](phase-3.4-verification.md) for fresh database preservation evidence, owner checklist status, browser evidence and limitations. Phase 3 awaits formal acceptance and commit; Phase 4 remains unauthorized.

## Phase 4

Phase 3 closed at b0889cf. Phase 4A approved; storefront SSR, discovery and detail implemented with existing catalog rules and shared sage/glass presentation. No cart/payment/review functionality or model changes. Managed 123 PostgreSQL tests passed. See [Phase 4 verification](phase-4-verification.md) for recovery, actual browser and preservation evidence, HTMX registry blocker and outstanding acceptance. Phase 4 remains open; Phase 5 not authorized.


Phase 4.1 refinement: editorial ivory/sage storefront, generated photographic category and hero assets, restrained glass navigation, local HTMX 2.0.8 build integration, and light sage footer. See docs/phase-4.1-verification.md for provenance, actual checks and outstanding owner acceptance. Phase 4 remains open.

## Phase 4 final closure preparation

Phase 4 owner accepted 25/25 gallery/navigation and visual checks. Distinct actual merchandise photography is required before commercial launch; repeated HTMX gallery replacement testing deferred until relevant workflow; comprehensive WCAG and performance audits deferred to Phase 9. See [accepted limitations](phase-4.2-verification.md).

## Phase 5 shopping implementation

Shopping implementation is in progress: session guest cart, persistent customer cart, saved items and wishlist, with additive migrations and server-authoritative catalog pricing. See `docs/phase-5-design-specification.md` and `docs/phase-5-verification.md` for scope, evidence and outstanding acceptance. Phase 6 is not started.

Continuation: 145 isolated PostgreSQL tests passed; authenticated merge retry and feedback reinitialization implemented. Remaining acceptance and verification gaps are itemized in the Phase 5 verification report.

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
