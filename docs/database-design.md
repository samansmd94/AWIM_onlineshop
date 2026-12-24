# Database design

No schema changes. Dedicated demo slots use separate PostgreSQL instances. A private projection manifest is described in the [verification record](awim/predeployment.md).

**Current checkpoint (Step 112):** local MVP accepted, including owner-local browser, manual accessibility and isolated production rehearsal. Final owner Git checkpoint pending. See [final acceptance](final-acceptance.md); earlier phase statements below are historical.

Phase 1 creates accounts.User in accounts/0001_initial. Its unique mobile identifier is an 11-character domestic ASCII string in the form `09xxxxxxxxx`, matching `^09[0-9]{9}$`. Username is absent. Django's password and permission infrastructure stays available for staff. Migration `0002_localize_user_labels` changes the Persian model labels in migration state. Migration `0003_domestic_mobile` converts legacy international values before narrowing the field, then installs the domestic database constraint. Phase 2 reuses domestic identifiers for OTP and verification.

| Planned relationship | Integrity |
|---|---|
| User → OTP challenges and addresses | Opaque challenges, keyed code digests, expiry and atomic use. One default address per user |
| Province → cities → addresses and shipping rules | City or province rule scope, deterministic precedence |
| Category → products → SKUs, images, offers | SKU owns price and stock, with one default SKU for a simple product and unique option combinations for variants |
| User → cart, favorites and saved items | Unique customer cart, unique cart/SKU, customer/product and customer/SKU pairs |
| User → orders → lines and reservations | Customer-scoped checkout key, immutable snapshots, positive quantities and bounded reserved counts |
| Order → attempts, shipment and history | Unique provider references, idempotent transitions, recorded fulfillment and reconciliation |
| Verified and finalized paid order line → review | One review per customer/product, 1–5 rating, public aggregates from approved rows |

Protect commercial history from routine deletion. Use snapshots to retain historical delivery, contact, SKU, price, discounts, shipping and totals. Lock SKUs in stable order for reservations, release and deductions. Do not hold database transactions across provider calls.

## Phase 2 additions

The shipping app introduces provinces and cities. A city name is unique within its province. An address references an owner and a city, with a conditional unique index for the owner's default address. Accounts adds OTP challenge, lock scope, and failed verification tables. Challenge rows retain timestamped send attempts and contain a keyed code digest. Failure rows record mobile-scoped verification failures independently of the challenge lifecycle. The two additive migrations preserve the three Phase 1 accounts migrations and their data.

Phase 2.1 adds active flags to provinces and cities through `shipping.0002_city_is_active_province_is_active`. Existing records default to active. Existing addresses retain their references. Province membership is derived from the city, with form validation checking both selections against active shipping geography.

Phase 2.2 adds nullable `OtpChallenge.consumed_at` in
`accounts.0005_otpchallenge_consumed_at`. Historical rows stay null and retain
their existing closure state and contribution to rate limiting. The migration
adds one column and does not backfill or delete challenge records.

Model and form validation enforce the postal-code format. A database constraint remains pending deployment data audits.

## Phase 3 catalog

Catalog migration `0001_initial` adds parent categories, primary and additional category assignments, normalized attributes/values, product specifications, variation configuration and SKU value assignments, variants, promotions with optional SKU targets, and images. PostgreSQL constrains duplicate identifiers, combinations and covers, monetary positivity and discount windows. Product status and publication time support paginated public queries. Cross-relation consistency is checked by admin forms and locked workflows.

## Phase 3.1

Catalog migration `0002_product_selling_and_sku` adds a nullable parent code, sale flag and PostgreSQL sequence. Existing simple SKU values remain the source of their product codes.

## Phase 3.2

The single assigned category is authoritative; legacy extra relationships are retained. Product kind derives from variation configuration, with existing SKU conversions guarded. The refined Persian administration and its verification are recorded in [Phase 3.2 verification](phase-3.2-verification.md). Phase 3 awaits final owner acceptance.

## Phase 3.3

The parent SKU is editable through the locked shared-namespace allocator; simple products share their default variant SKU and variable parent edits preserve variant SKUs. The consolidated variation editor infers dimensions from validated combinations, with pricing and inventory in a separate synchronized section. Existing descriptive specifications remain read-only, and new inline discounts are product-wide while legacy targeted discounts remain unchanged. No new migration or dependency is needed. See [Phase 3.3 verification](phase-3.3-verification.md) for actual checks, limitations and owner acceptance. Phase 3 remains open; Phase 4 is not authorized.

## Phase 3.4

Integrated descriptive attributes, controlled draft-only variation correction/conversion, and permission-checked transactional deletion of eligible catalog products preserve sellable identity and physical media. Additive catalog.0004 introduces durable retired SKU reservations; owner migration pending. See [Phase 3.4 verification](phase-3.4-verification.md) for results, historical fingerprint discrepancy, limitations and acceptance instructions. Phase 3 remains open.

## Phase 5 shopping implementation

Shopping implementation is in progress: session guest cart, persistent customer cart, saved items and wishlist, with additive migrations and server-authoritative catalog pricing. See `docs/phase-5-design-specification.md` and `docs/phase-5-verification.md` for scope, evidence and outstanding acceptance. Phase 6 is not started.

Continuation: 145 isolated PostgreSQL tests passed; authenticated merge retry and feedback reinitialization implemented. Remaining acceptance and verification gaps are itemized in the Phase 5 verification report.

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

Catalog 0010 introduces one presentation per configured root. Catalog 0011 adds optional image alt_en. Catalog 0012 adds immutable CommercialChange snapshots with operation uniqueness and a PostgreSQL update/delete guard. Orders 0005 adds OperationalEvent with unique event keys and a one-to-one decision link. Store 0001 adds singleton settings, policy revisions and former slugs. No legacy history was backfilled. New default content types and permissions are separate from the retained business projection.

See [acceptance evidence](awim/phase-6-acceptance.md) and [operator guide](awim/phase-6-operational-guide.md).

## Phase 8A local product discovery

No new tables, migrations, roles or triggers. Discovery uses existing parent and variant identities, discounts, active reservations and store configuration. Standalone pulls use a read-only repeatable-read transaction. No synchronization ledger is maintained.
