# Architectural decisions

Reuse the existing OTP and mock gateway with slot-specific storage. Reset by creating a new slot. Keep OS patch candidates separate pending review. [Evidence](awim/predeployment.md).

**Current checkpoint (Step 112):** local MVP accepted, including owner-local browser, manual accessibility and isolated production rehearsal. Final owner Git checkpoint pending. See [final acceptance](final-acceptance.md); earlier phase statements below are historical.

| Approved choice | Alternative and reason |
|---|---|
| Django SSR modular monolith | A separate SPA or service topology adds build, API and operational complexity for the MVP |
| Custom AbstractUser with phone identity from first migration | A user profile tied to Django's username model would leave two identities and make future migration harder |
| PostgreSQL shared state | SQLite does not provide equivalent locking behavior. Redis and Celery add deployment requirements before measured need |
| SKU as sellable unit, integer Toman | Product and SKU prices would duplicate authority. Floating point is unsuitable for exact totals. Convert currency at the verified gateway boundary |
| Order snapshots and reservations | Live links alone cannot preserve history. Reserve before redirecting, reconcile late verified payments, and avoid network calls inside transactions |
| Docker Compose for local PostgreSQL | Native PostgreSQL can be used explicitly. Compose limits host-wide installation and aligns the major version |
| Django storage abstraction | Local storage serves the MVP. Provider-specific storage calls would couple catalog operations to infrastructure |
| Storefront toasts use Django messages and lightweight JavaScript | Phase 2.2 covers RTL, escaped text, dismissal and isolated feedback without an added dependency |

## Persian administration labels

Use Django's existing admin site for Persian branding and the dashboard heading.
Set the display name for accounts in its app configuration and the user names
in model metadata. Keep the existing app label, model, database identifiers, and
admin URLs. Django's Persian catalog handles built-in labels where translations
are available. Mark project-owned labels for translation and provide Persian copy.

Migration `accounts.0002_localize_user_labels` records singular and plural model options in
migration state. It has no schema or data operations. The initial migration is
preserved.

## Domestic mobile identity

Use the domestic form `09xxxxxxxxx` as the database and authentication identifier. Normalize
domestic, `+98`, and `0098` input, including Persian and Arabic digits and
ordinary spaces, before looking up or creating an account. Retain the database
unique constraint and enforce the canonical format with a database check.
Convert to international format at an SMS provider boundary when required.

The atomic migration preflights existing mobile values and reports invalid or
colliding account IDs without including phone numbers. It converts the existing
values before reducing the field length. Reversal widens the field first and
restores the original international representation.

## Customer sign-in and saved addresses

Use session-bound UUID challenges and SHA-256 keyed digests using a dedicated OTP secret in production. Development can fall back to Django's secret. Serialize OTP issuance with PostgreSQL locks on the mobile scope followed by the network scope. Verification uses the same mobile scope to serialize counters, consume challenges and provision customers. Use rolling one-hour windows and retain failed attempts across resends. Use a digest of the server-provided remote address for the network scope. Proxy deployments must establish the correct trusted client address before enabling dispatch. Deliver outside the database transaction and close a challenge if delivery fails. The development console displays the code and a masked number. Production dispatch stays disabled until a real SMS adapter is configured.

Addresses reference cities, with provinces derived through the city relationship. Staff manage the geography in Django admin. Confirm coverage before checkout depends on these records. Address writes lock the owner row and a conditional unique constraint enforces at most one default. The first address becomes the default and deleting the default promotes the oldest remaining address.

## Phase 2.1 session isolation

Route the /admin/ mount to a dedicated host-only admin cookie scoped to /admin/. All other routes use a separate host-only storefront cookie. A server-side context marker rejects legacy sessions and prevents reuse of a session ID under the other cookie name. Django's session middleware selects the store before CSRF and AuthenticationMiddleware run. The two stores have independent session keys, CSRF secrets, login rotation and logout. Cookies are HttpOnly and SameSite=Lax, with Secure enabled in production. Admin cookies expire at browser close with Django's normal server-side expiry. Customer cookies use Django's configured session age.

Django admin uses its password workflow and expects the password backend. The storefront expects the OTP backend and exposes a permissionless customer principal, even for an identity with staff permissions. Customer views use the underlying identity only for explicitly owner-scoped data and profile fields. Keep the existing unique User identity and password data. The old shared session cookie is ignored after rollout, so both contexts require a fresh sign-in. Existing session rows are left to expire normally.

## Geographic dataset research

The development loader contains four hand-entered city examples across two provinces. It ships no imported dataset and creates missing rows while preserving existing records. It is intentionally incomplete and is for development verification only.

[OpenStreetMap](https://www.openstreetmap.org/copyright) offers data under ODbL with attribution and applicable share-alike obligations. Place records would need reconciliation against current official city status, names, province membership and delivery coverage. [geoBoundaries gbOpen](https://www.geoboundaries.org/api.html) publishes CC BY 4.0–compliant administrative boundary data. Its administrative levels do not establish a complete delivery-city roster. [UNFPA Iran census material](https://iran.unfpa.org/sites/default/files/pub-pdf/pocket_info_card-en.pdf) provides historical census reference information. No complete current official roster with confirmed reuse terms was verified. Obtain and validate current Ministry of Interior or Statistical Center records and reuse terms before production import.

## Phase 2.2 OTP lifecycle and account feedback

A successful OTP records consumption in the same PostgreSQL transaction as
closure and identity verification. Consumed challenges still count toward
hourly mobile and network limits. The resend cooldown applies to recent
unconsumed rows across sessions, including legacy rows with unknown outcomes.
Logout only affects the customer session. Persian retry messages distinguish a
cooldown from hourly restrictions using the latest applicable wait time.
`otp_status` uses the issuance rules to give a read-only snapshot for operators.

Postal input accepts ASCII, Persian, and Arabic digits and stores ten ASCII
characters with leading zeros. The address form preserves raw whitespace
through validation and shares the model format validator. All current
customer address writes use the owner-scoped form and address service. A
database format constraint is advisable as a separate guarded migration once
deployment data has been audited. Format validation alone does not establish
delivery validity.

The storefront uses a reusable native RTL confirmation dialog and a server
confirmation page without JavaScript. Django messages stay in their respective
sessions and the storefront renders escaped toast text. City selection updates
automatically, with a no-script submit and a recovery control on request failure.

## Phase 3 catalog

Phase 3 uses UUID-derived uppercase SKU codes with a normalized manual override and database uniqueness. Sorted value IDs form a hashed unique combination signature. Price ranges include every active SKU including zero-stock SKUs. Promotions use inclusive start and exclusive end, choose the lowest positive effective price, and break ties by promotion ID. Percentage prices round half up in integer Toman. Fixed reductions that are no longer valid after a price change are ignored. Price and inventory belong to the SKU. Public visibility excludes products whose primary category has an inactive ancestor. See the [catalog verification guide](phase-3-verification.md) for storage and operational limits.

## Phase 3.1

Phase 3.1 separates sales from visibility, keeps featured flags for future homepage merchandising, and applies product-wide discounts to later SKUs. See the [SKU and storage decisions](phase-3.1-verification.md).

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

Owner approved Phase 4.2 and accepted five limitations: individual demo photography deferred, repeated HTMX gallery swaps deferred, Phase 9 accessibility/performance audits, historical CSS/media-fingerprint limits, and no downloadable screenshots. Preserve native links/disclosures and existing identity/pricing rules. See [verification](phase-4.2-verification.md).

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

## Step 111B dependency verification

Django 5.2.20 and Pillow 13.0.0 locked; owner reported clean dependency
audits. Final isolated backend regression: 384 passed. See
`docs/phase-9-stage-3.md` for compatibility evidence and remaining
owner-local browser, accessibility and isolated production rehearsal gates.

## Step 116.7 — OTP enhancement startup and portable browser input

A deferred OTP script must not confuse input entered before initialization with
an unchanged server-rendered rejected value. Initialize the duplicate guard
from the rendered default and process valid current input once; retain the
in-flight and uncertain-response protection and ordinary no-JS form. The
browser suite uses platform-neutral paste and checks enhancement readiness.
CI discovers the tracked script and captures sanitized static/JS diagnostics;
see [CI browser regression diagnosis](ci-browser-regression.md).

## AWIM Phase 6 — operator management

The owner accepted the Phase 6.1 audit and selected enhanced Django Admin with targeted operational views sharing existing permissions and domain services. Complete technical development before commercial sourcing. Phase 6.2.1 uses saved-state diagnostics so form validation remains authoritative. See [scope and evidence](awim/phase-6.md).

## AWIM 6.2.2 — controlled recovery

Keep archived products outside ordinary edit and publication transitions. Use a dedicated change-plus-restore permission and signed confirmations with row-version checks. A restored record returns only to a selling-disabled draft. Each selected product and its Django history entry share one transaction. See the [operator and consistency notes](awim/phase-6.md).

## AWIM Phase 6 accepted scope

Keep Django Admin for record editing and add focused staff views. Department defaults preserve historical assets. Duplicate files independently and keep public storage semantics explicit. Use CSV with a bounded signed preview and a superuser gate for initial imports. Preserve atomic history and use internal refund decisions only. Retain current cookie-selected English and Persian URLs pending approval of a separate route migration. Do not advertise equivalent hreflang pages without distinct URLs.

See [acceptance evidence](awim/phase-6-acceptance.md) and [operator guide](awim/phase-6-operational-guide.md).

## Phase 7A deployment decisions

Retain the Stage 3 stack for reproducibility. Use an independent Compose project per environment and a schema-owner job to limit runtime privileges. Keep PostgreSQL private, route HTTPS through an unprivileged proxy and keep staging authentication on every route including media and callbacks. Local test transports establish application behavior only. Protect recovery by restoring to new projects and retaining immutable snapshots. Keep hosting and provider decisions portable. See [evidence](awim/phase-7-execution.md).

The owner accepted the local Phase 7A scope after 12 successful manual checks. Treat external sandbox, live provider, hosting and commercial launch approvals as separate decisions. The proposed pre-hosting provider checkpoint has no execution authorization.

Phase 7A-E retained the adapters and disabled rehearsal networking. Published SDK examples do not establish active sandbox access or localhost permission. Require [official clarification](awim/phase-7ae-verification.md) before external execution.

## Phase 8A local product discovery

Choose Torob Product API v3 for in-process rehearsal based on the [official contract](https://github.com/Torob/Torob-Sync/blob/main/product_api_v3.md). Use PyJWT with cryptography for Ed25519 verification. Generate on demand to avoid stale copies and new background infrastructure. Hosted activation requires separate authorization.
