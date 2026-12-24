# Development roadmap

Current sequence: completed 0–6 and 7A, independent 7A-E complete with external checks pending, 8A local acceptance pending, consolidated engineering and demonstration with owner-gated GitHub publication, 7B hosted infrastructure and providers, 8B hosted Torob, 9 commercial catalog and public launch.

## Current AWIM commercial roadmap — technical platform first

This owner-approved AWIM launch sequence supersedes the older Green Jewelry MVP phase numbering for future work. The original milestone table and reports below retain their historical numbering and acceptance evidence. The revised sequence follows [AWIM Phase 4](awim/phase-4.md) and [Phase 5](awim/phase-5.md). In particular, historical MVP Phase 5 meant cart/wishlist, Phase 6 checkout/shipping, Phase 7 simulated payments, Phase 8 reviews, Phase 9 isolated deployment preparation and Phase 10 launch; these are not the current AWIM Phase 5–8 titles. Existing capabilities remain part of the accepted foundation.

| Phase | Current objective and status |
|---|---|
| 0 | Project planning and architecture — complete |
| 1 | Technical foundation — complete |
| 2 | Core e-commerce functionality — complete |
| 3 | Advanced storefront and customer experience — complete (including 3.3 internationalization) |
| 4 | Bilingual functionality and commercial readiness — accepted, committed at ace3ffb |
| 5 | Commercial integrations and integrated verification — accepted and committed at 1af1f13 |
| 6 | Technical catalog and store management readiness — [6.1 accepted, 6.2.1 accepted](awim/phase-6.md) |
| 7 | Production deployment and live integration verification — not authorized/started |
| 8 | Torob integration and technical launch preparation — pending |
| 9 | Real commercial catalog preparation and public launch — pending |

### Mandatory Phase 7 gates

| Subphase | Objective |
|---|---|
| 7.1 | Production infrastructure and hosting |
| 7.2 | Domain, HTTPS and production security |
| 7.3 | Live Kavenegar integration verification |
| 7.4 | Live Zarinpal integration verification |
| 7.5 | Complete live commercial purchase verification |
| 7.6 | Monitoring, backups and restoration rehearsal |
| 7.7 | Production performance and security verification |
| 7.8 | Final production acceptance |

Phase 7.3 requires authorized account setup, real OTP delivery and successful use, incorrect/expired OTP rejection, resend behavior, provider error handling and successful continuation to checkout. Phase 7.4 requires authorized merchant configuration, provider connectivity, controlled successful and cancelled payment verification, callback/verify consistency, order/payment transitions, financial amount consistency, reconciliation and actual merchant settlement evidence. All real-money verification requires separate authorization and an eligible authorized merchant account holder. Phase 7.5 requires a complete real customer journey, real authentication, approved real shipping, authorized live payment, order confirmation, administrative fulfillment, reconciliation and appropriate customer notifications. These are mandatory gates before public commercial launch. Phase 5 technical acceptance records mocked provider integration only; live services and commercial launch remain unaccepted.

Phase 9 covers sourcing, rights, verified specifications, approved prices, stock and activation. Any live gate requiring merchandise remains open until eligible evidence exists. Phase 7 also requires approved shipping policy, provider/account eligibility, legal/privacy/returns/commercial policies, trusted proxy, restricted egress, alerting, deployment security/performance checks and restoration rehearsal. Phase 8 Torob onboarding follows final production acceptance. The advanced automated discovery, supplier/procurement, pricing, multi-vendor and analytics/AI roadmap stays deferred. See [production runbook](deployment-runbook.md) for deployment boundaries and [Phase 5 audit](awim/phase-5.md) for evidence.

## Historical Green Jewelry MVP roadmap

| Phase | Scope and current status |
|---|---|
| 0 | Architecture and approval — complete |
| 1 | Foundation — closed at b7e2b27 |
| 2 | OTP and customer accounts — closed at 48dcdce |
| 3 | Catalog and administration — closed at b0889cf |
| 4 | Approved storefront design and discovery — accepted |
| 5 | Cart, wishlist and saved items — accepted |
| 6 | Shipping, checkout, reservations and orders — accepted |
| 7 | Simulated payments and fulfillment — accepted locally; genuine provider deferred |
| 8 | Verified-purchase reviews and ratings — closed at a0c627d |
| 9 | Quality assurance and isolated deployment preparation — local MVP accepted; final Git checkpoint pending |
| 10 | Actual launch/commercial provisioning — not authorized |

At each gate report files, migrations, dependency changes, commands and verified results, manual checks, security, limitations, commit message and proposed next phase. Work directly in the repository and record which checks ran in the managed session and which were verified locally by the owner. Wait for explicit approval before starting the next phase.

## Outstanding requirements

Commercial launch requirements and deferred polish are consolidated in
[final acceptance](final-acceptance.md). Historical milestones below record
status at the time of execution, not current pending work.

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

The seven local checkpoints cover the accepted lifecycle closure through integrated operational verification. The owner accepted all 42 Phase 6.8 checks. Phase 7 requires separate authorization. The approved sequence remains technical readiness before sourcing. Phase 7 requires deployment approval and live provider evidence, Phase 8 covers Torob and technical launch preparation, and Phase 9 covers real merchandise, commercial policies and public launch.

See [acceptance evidence](awim/phase-6-acceptance.md) and [operator guide](awim/phase-6-operational-guide.md).

## Phase 7A local engineering handoff

The [7A matrix](awim/phase-7a-acceptance.md) separates local results, owner review and remaining external gates. Phase 7B requires separate authorization for procurement, restricted staging, DNS, TLS, hosted verification and operator-approved integrations. Keep Phase 8 Torob preparation and Phase 9 merchandise and public launch separate.

Phase 7A local pre-deployment engineering is complete and owner accepted. The [proposed provider checkpoint](awim/phase-7.md#proposed-pre-hosting-provider-checkpoint) awaits separate approval. IranServer remains a preferred candidate. Ownership and registration of awim.ir and awim.shop remain unverified. Phases 7B, 8 and 9 have not started.

The subsequently authorized [7A-E assessment](awim/phase-7ae-verification.md) completed independent work. Await provider clarification before external testing. No hosted phase has begun.

## Approved parallel pre-hosting sequence

Phases 0–6 and 7A complete. 7A-E independent work accepted with external gates open. Proceed locally through 8A before separately authorized 7B hosted infrastructure and provider checks, 8B hosted Torob acceptance, then 9 real catalog and public launch. Earlier sequences are historical.

The final source milestone includes the AWIMShop infrastructure migration and payment reliability corrections. Owner acceptance and publication are distinct from hosted clearance. No Phase 7B, 8B or 9 activity is authorized here.
