# Development roadmap

| Phase | Scope |
|---|---|
| 0 | Architecture and approval |
| 1 | Environment, settings, assets, custom user, Persian admin labels, domestic mobile migration, documentation and tests. Closed at baseline commit `b7e2b27` |
| 2 | OTP using existing domestic mobile identifiers, development SMS, profiles, geography foundation and addresses. Closed at commit `48dcdce` |
| 3 | Catalog, SKU inventory and pricing, discounts, storage, administration, 100 demo products. Awaiting owner acceptance |
| 4 | Obtain visual approval covering homepage, cards, product detail, cart, auth, desktop/mobile navigation, typography, tokens, spacing, forms and motion. Then implement storefront, discovery and notifications |
| 5 | Cart, guest cart merging, wishlist, saved items and HTMX |
| 6 | Shipping rules, checkout collection of missing required customer and delivery information and reuse of saved details, reservations, orders, history and fulfillment |
| 7 | Mock payments, verification, reconciliation and verified Zarinpal integration when available |
| 8 | Reviews, account improvements, related products and draft informational pages. Implementation, migration, verification and owner acceptance complete; Git checkpoint pending owner execution |
| 9 | End-to-end, security, accessibility, performance and SEO verification. Awaiting separate authorization |
| 10 | CI completion, deployment preparation, backups and launch review |

At each gate report files, migrations, dependency changes, commands and verified results, manual checks, security, limitations, commit message and proposed next phase. Work directly in the repository and record which checks ran in the managed session and which were verified locally by the owner. Wait for explicit approval before starting the next phase.

## Outstanding requirements

- Integrate a production SMS provider and obtain complete, verified Iranian province and city data.
- Audit deployment postal codes before adding a database format constraint.
- Schedule OTP cleanup using the existing retention command.
- Add automated browser testing with Playwright.
- Merge guest carts in Phase 5 and collect missing required customer and delivery information in Phase 6 checkout.

## Phase 3.1

Phase 3 and Phase 3.1 await final owner acceptance after development migration and browser verification. Phase 4 requires separate approval.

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

Phase 4A/4/4.1/4.2 completed and accepted; final commit pending. Phase 5 not started. Future gates: actual merchandise photos before commercial launch; repeated HTMX gallery swap tests when relevant workflow exists; comprehensive WCAG and performance audits in Phase 9. See [verification](phase-4.2-verification.md).

## Phase 5 shopping implementation

Shopping implementation is in progress: session guest cart, persistent customer cart, saved items and wishlist, with additive migrations and server-authoritative catalog pricing. See `docs/phase-5-design-specification.md` and `docs/phase-5-verification.md` for scope, evidence and outstanding acceptance. Phase 6 is not started.

Continuation: 145 isolated PostgreSQL tests passed; authenticated merge retry and feedback reinitialization implemented. Remaining acceptance and verification gaps are itemized in the Phase 5 verification report.

## Phase 5 formal technical acceptance — 2026-12-04

Phase 5 implementation and technical acceptance are complete; repository commit remains pending owner authorization. Phase 6 is not started. Earlier interim status and test failures above are historical evidence. Owner acceptance: Phase 5.1 29/29, Phase 5.2 22/22, Phase 5.3 14/14 (65/65 combined). All 16 controlled browser cases passed owner-locally in 17.14s, and all seven documented limitations were explicitly accepted. See [final verification](phase-5-final-verification.md) for evidence, limitations and final inventory.

Phase 6 recovery: initial checkout, shipping and reservation implementation saved; 179 PostgreSQL tests passed. Full Step 93 verification and owner acceptance remain pending. See docs/phase-6-verification.md. Phase 7 not started.

Phase 6 scope-freeze continuation: 202 PostgreSQL tests passed; remaining acceptance gaps recorded in docs/phase-6-verification.md. Phase 7 not started.

### Current Phase 6 status (Step 96)

Phase 6 implementation complete; development migrations applied previously.
The owner accepted Step 95.2 checkout and standard development workflow
(10/10 focused manual checks). Use the owner-controlled server on
127.0.0.1:8000, config.settings.development, green_jewelry, original media
and development console OTP. The three authorized temporary shipping rates
are Kurdistan 50,000, Saqqez 30,000 (both free at 500,000 Toman), Sanandaj
disabled; Tehran remains unconfigured. These are not commercial rates.
The six-stage RTL checkout stepper supports profile reuse/editing and
selected-address preservation; unpaid orders remain awaiting payment.
Step 95.3 corrects Persian admin names for shipping and reservations.
Latest focused PostgreSQL selections: 6 admin/shipping and 2 checkout
cases passed in Step 95.3. Owner-local final Chrome: 17 passed, 26 deselected
in 28.54s; administration inspection 3/3 passed; development shipping
service verification 10/10 passed. Historical 43-case Chrome and 80/80
responsive evidence remains attributed to the earlier revision. Owner
approved deferral to Phase 9 of physical native-select keyboard checks
(0/25 executed), actual screen-reader testing, manual no-JavaScript and
comprehensive accessibility/performance audits. These are not passes.
Other unconfirmed checklist items remain separately outstanding.
Phase 6 implementation and focused owner acceptance complete; Git
checkpoint pending owner execution.
Phase 7 not started: Zarinpal sandbox first, server-verified payment and
idempotent callbacks before inventory finalization and paid fulfillment.
See the Phase 6 design and verification documents for evidence.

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
