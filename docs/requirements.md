# Requirements

Demonstration registration, order and payment scenarios must use isolated synthetic data, console OTP and test receipts. See [owner checks](awim/demo.md).

**Current checkpoint (Step 112):** local MVP accepted, including owner-local browser, manual accessibility and isolated production rehearsal. Final owner Git checkpoint pending. See [final acceptance](final-acceptance.md); earlier phase statements below are historical.

Green Jewelry (گرین جولری) is a Persian RTL single-vendor fashion jewelry shop for Iran. The MVP supports 100 distinct local demo products, simple and variable SKUs, offers, normalized search and filters, responsive listings of 20 products, product galleries, guest cart, OTP-only customer access, delivery addresses, checkout and simulated payment, order history, favorites, saved items, and moderated verified reviews. Staff use Django admin with password authentication.

All customer-facing and administration-facing interface text must be in Persian unless the owner explicitly approves an exception. This includes application and model labels, form labels, validation messages, navigation, buttons, notifications, and status descriptions. Keep internal Python and database identifiers, technical documentation, and developer-facing code in English.

Use Persian digits and Jalali dates for display, timezone-aware timestamps, and fixed integer Toman values. Reserve inventory for 20 minutes by default. City rules override province rules. Free-shipping thresholds use discounted merchandise subtotal. Block checkout if no rule applies. A successfully verified and inventory-finalized paid purchase enables one 1–5 star review per customer per product, without requiring delivery. Publish and aggregate approved reviews only.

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

## Phase 8 — historical implementation milestones (Steps 102–105.2)

The following milestones describe their status at execution time; the Step 106 closure below supersedes pending acceptance and migration statements.

Verified-purchase reviews, revision-based moderation, public rating aggregation and customer review history are implemented in the working tree. See `docs/phase-8-verification.md` for policy, migration inventory, verification and outstanding acceptance. At Step 102, Phase 8H and the original database migration remained separately controlled; Phase 7 provider restrictions and Phase 9 quality requirements remain unchanged.

Step 103.1: historical variation and delivered-event dates, alternate purchase eligibility, append-only evidence audit and durable invalidation are implemented. Intermediate isolated PostgreSQL regression: 330 passed; see Phase 8 verification for measured query counts, five pending review migrations and owner-local browser acceptance. Phase 8 remained open at that milestone.


## Step 105.2 — Verified-payment-based review eligibility

Owner-approved permanent replacement of the earlier delivery-based rule. A paid
order with verified matching IRT payment, permitted provider/environment and all
reservations consumed qualifies during pending, confirmed, processing, shipped or
delivered fulfillment. Cancelled and expired fulfillment, refunded payments and
unverified/reconciliation payment attempts remain excluded. Production continues
to reject simulated evidence. Awaiting-review cards display the verified payment
timestamp in Jalali format, with a delivery date only when historically recorded.
Original evidence, revisions, moderation, ownership and invalidation behavior
remain protected. At Step 105.2, pending migration 0006 incorporated the new policy; migrations
0001–0005 remain unchanged. Startup remains uv run python manage.py runserver.

## Phase 8 closure — Step 106 (2026-12-07)

Phase 8 implementation, all six development database migrations, automated
verification, and owner functional/visual acceptance are complete. Owner
acceptance: 38/38, no outstanding feedback. Full isolated PostgreSQL regression:
347 passed (22.30s); final owner-local browser: 4 passed, 48 deselected (8.94s).
Git checkpoint is pending owner execution. Phase 9 awaits separate authorization.
See [Phase 8 verification](phase-8-verification.md) for the complete final evidence, scope limitations and inventory.

The delivery-based review requirement is permanently superseded. Customers may
review immediately after verified payment and inventory finalization on their own
paid order containing the historical product. Pending, confirmed, processing,
shipped and delivered fulfillment qualify; cancelled and expired do not.
Matching amount/currency, consumed reservations and permitted provider/environment
are mandatory. Mock/test and Zarinpal/sandbox evidence is development/testing only;
production rejects simulated evidence. Approved revisions alone contribute to
public ratings. Alternative valid purchases, durable invalidation, immutable
original evidence, revision history, moderation/replies, withdrawal/resubmission
and public identity privacy remain in force.

Ordinary development uses the original database/media, development settings and
port 8000: `uv run python manage.py runserver` (locked alternative:
`uv run --locked python manage.py runserver`). Defaults are mock and external
network off; explicit environment overrides are preserved. No command-line payment
variables are required. Genuine external sandbox transactions, provider minimum
amount uncertainty and conservative ambiguous-response handling remain as recorded
in Phase 7; production payment activation is prohibited. Phase 9 physical native
select keyboard, screen-reader, comprehensive manual no-JavaScript, accessibility
and performance verification remain deferred, not Phase 8 implementation failures.

## Phase 9 Stage 2 checkpoint (Step 109/109.1)

The accepted Phase 8 Git baseline is `a0c627d`; Stage 1 is accepted. Stage 2
corrections and targeted verification are recorded in `docs/phase-9-stage-2.md`.
Verified-payment review eligibility remains independent of delivery. Production
payment/SMS activation remains prohibited. Stage 3 comprehensive verification
and deployment preparation await separate authorization; historical checkpoints
above are retained as history.

## Stage 3 preparation (Step 110)

See `docs/phase-9-stage-3.md` for verification status and blockers and
`docs/deployment-runbook.md` for the isolated production-like rehearsal.
Final regression, owner acceptance and commercial activation remain gated.

## AWIM Phase 6 accepted scope

Operators use Persian Django Admin and a permission-gated operations dashboard. Preserve selling-disabled restoration and duplication, separate stock reservations from physical history, require confirmed CSV dry runs, and keep simulated orders outside production totals. Business policies require controlled publication. Temporary suspension must preserve existing payment verification.

See [acceptance evidence](awim/phase-6-acceptance.md) and [operator guide](awim/phase-6-operational-guide.md).

## Phase 7A release gates

See the [local acceptance matrix](awim/phase-7a-acceptance.md). Require a restricted runtime role, isolated storage and deterministic test-only orders, guarded credentials and hostnames, authenticated staging, recovery rehearsal, migration and readiness checks and sanitized operational evidence. Keep all external activation separate. Verify current provider conditions, protected hosted TLS, off-site restoration, alerting, capacity and security before hosted acceptance.

## Phase 8A local product discovery

Keep external discovery off by default. Local inspection must reject private, disabled, unpublished and demo offers, preserve unavailable stock semantics, and use authenticated synthetic requests only. See [acceptance](awim/phase-8a-acceptance.md).
