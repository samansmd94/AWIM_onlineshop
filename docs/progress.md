# Progress

Six synthetic browser orders and full local regression recorded. Security review, owner acceptance and subsequent publication remain open. [Evidence](awim/predeployment.md).

**Current checkpoint (Step 112):** local MVP accepted, including owner-local browser, manual accessibility and isolated production rehearsal. Final owner Git checkpoint pending. See [final acceptance](final-acceptance.md); earlier phase statements below are historical.

## Phase 1 status

The owner accepted the Phase 1 implementation, documentation, local technical verification, and Git ignore hardening. Phase 1 is formally closed at initial Git commit `b7e2b27`.

The foundation includes a Persian RTL homepage and native Django admin with Persian branding, dashboard heading, accounts and user labels. Staff sign in with a mobile number and password. Mobile identifiers are unique 11-character ASCII strings in the form `09xxxxxxxxx`. The shared normalizer handles domestic and international input, Persian and Arabic digits, and ordinary spaces.

The custom user is created in `accounts.0001_initial`. Migration `accounts.0002_localize_user_labels` records localized model labels. Migration `accounts.0003_domestic_mobile` converts legacy identifiers and enforces the domestic format.

## Owner-verified local results

The owner verified these results in the normal local terminal.

- PostgreSQL 17.12 was healthy under Docker Compose. All 21 migrations applied successfully, including `accounts.0003_domestic_mobile`. The owner backed up the database outside the repository before applying the migration.
- The existing superuser was preserved. The development database had one user, one superuser, zero invalid stored mobile formats, and a mobile field maximum length of 11.
- All 31 PostgreSQL tests passed in 0.30 seconds. Ruff linting and formatting passed, with 30 Python files verified for formatting. The Python lockfile check passed.
- Tailwind CSS and Vazirmatn assets built successfully. Django system checks reported zero issues and the migration consistency check found no model changes.
- The development server started. Admin login, logout, user listing and user detail requests succeeded. The homepage and static assets loaded. The Persian admin branding and labels had also passed the owner's earlier browser check.
- Verified environment versions were Python 3.14.7, Django 5.2.19 LTS, uv 0.13.9, Node.js 24.22.3, npm 11.19.1, Tailwind CSS 4.3.5, and PostgreSQL 17.12. The npm lockfile pins Fontsource Variable Vazirmatn 5.3.0.

## Managed-session verification

- The workspace and Git roots resolve to `GreenJewelry-OnlineShopProject`. Direct repository writing was verified. Git metadata is readable and the index is empty. The managed profile restricts writes to Git metadata.
- Django system checks, Ruff linting and formatting, the offline Python lockfile check, frontend asset compilation, and Docker Compose configuration validation passed.
- The migration dry run reported no model changes. The session could not check live migration history because PostgreSQL loopback access was denied. The database-independent suite passed 23 tests and deselected eight PostgreSQL-dependent tests.
- Docker Compose could not connect to the Docker Desktop socket. Django's PostgreSQL connection was denied before `SELECT 1` could run. The local verification commands are in the [README](../README.md).

## Final Git ignore hardening

- The owner approved the final Git ignore hardening.
- The ignore rules cover local environment variants, database backups and dumps, patch and diff exports, Python and Node environments and caches, coverage and browser test output, generated assets, runtime media and logs, and common operating system and editor artifacts. Use the root-level `backups/`, `dumps/`, or `.patches/` directories for local artifacts kept inside the repository.
- Git ignore checks verified both exclusions and tracking eligibility. Approved secret-free templates use `.env.example` or `.env.<environment>.example`. Manifests, lockfiles, migrations, source files, fixtures, and documentation remain eligible.

## Phase 2 implementation and verification

- Implemented Persian customer OTP sign-in and registration, session-based authentication and logout, profile editing, province and city administration, and customer-owned saved addresses with a default.
- Added shipping migration `0001_initial` and accounts migration `0004_otpchallenge_otpscope_otpfailure_address`. The accounts Phase 1 migrations and both dependency lockfiles are unchanged. The Phase 1 migration test still exercises forward and reverse conversion and now restores the latest migration state during teardown.
- Django system checks, Ruff lint and formatting, the offline uv lockfile check, Tailwind and font build, countdown JavaScript syntax, Compose configuration validation, and Git whitespace checks passed. The migration dry run reported no model changes. PostgreSQL denied the history check.
- Pytest collected 41 tests, including the 31 Phase 1 cases. The database-independent run passed 24 cases. The PostgreSQL run stopped during test database setup because loopback access was denied. Docker Compose could not connect to the Docker Desktop socket. The subsequent acceptance record below supersedes these initial managed-session limitations.
- Production SMS remains disabled. Geography is staff-managed and requires verified coverage before checkout. OTP event and scope records currently have no automated retention job. Guest cart integration is deferred to the cart phase. Phase 3 awaits explicit approval.

## Phase 2.1 corrections

- The owner verified the original Phase 2 locally with all 23 migrations applied, 41 passing PostgreSQL tests, and successful lint, format, dependency, build, Django, migration, whitespace and startup checks. Manual testing prompted the Phase 2.1 corrections.
- Added separate admin and customer session contexts, password-only admin access, OTP for active staff identities as customers, optional profile editing, reusable Persian customer layouts and form styling, and dependent active province and city selection. Added development geography loading and opt-in OTP retention cleanup.
- The Phase 2.1 managed session passed 31 database-independent cases and collected 56 total cases. The owner subsequently verified the full PostgreSQL suite and reported 37 of 39 browser checks for Phase 2.1.

## Phase 2.2 acceptance

The owner verified Phase 2.1 with 56 PostgreSQL tests, four concurrency tests
and 37 of 39 browser checks. Phase 2.2 implementation and automated verification
are now recorded in the [verification report](phase-2-verification.md).
The owner passed 31 of 31 Phase 2.2 browser checks. The closure review confirmed that accounts.0005 is applied, the migration plan is empty, and all 76 PostgreSQL tests pass, including four concurrency cases. Phase 2 is closed at commit `48dcdce`. Phase 3 awaits explicit approval.

## Phase 3 catalog

Phase 3 catalog recovery and implementation are documented in the [catalog verification guide](phase-3-verification.md). Phase 3 awaits owner acceptance and a final Git commit. Phase 4 remains gated on separate approval.

## Phase 3.1

The owner reported 51/64 Phase 3 browser checks passed. The fresh Phase 3.1 isolated PostgreSQL run passed 101 tests in 4.80 seconds. See the [acceptance guide](phase-3.1-verification.md).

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

Phase 4 owner functional/visual acceptance approved (25/25, 0 failed/unverified); previous Phase 4.1 44/45 preserved historically. All five limitations accepted. Final isolated PostgreSQL 129 passed in 6.43 s; catalog and recovery media hashes matched. Final commit pending; Phase 5 not started. See [verification](phase-4.2-verification.md).

## Phase 5 shopping implementation

Shopping implementation is in progress: session guest cart, persistent customer cart, saved items and wishlist, with additive migrations and server-authoritative catalog pricing. See `docs/phase-5-design-specification.md` and `docs/phase-5-verification.md` for scope, evidence and outstanding acceptance. Phase 6 is not started.

Continuation: 145 isolated PostgreSQL tests passed; authenticated merge retry and feedback reinitialization implemented. Remaining acceptance and verification gaps are itemized in the Phase 5 verification report.

Cart layout correction: directly served shopping stylesheet, eight cart widths measured, and 154 PostgreSQL regression tests passed. See Phase 5 verification for remaining gaps.

Wishlist and notification continuation: 161 PostgreSQL tests passed; wishlist requires the two pending shopping migrations in the owner database. See Phase 5 verification for browser and static-file evidence.

Phase 5.1: server-resolved automatic variation selection, serialized automatic cart quantities, variant-preserving cart links and shared editorial button styles. See docs/phase-5.1-verification.md for 163-test result, browser evidence and remaining acceptance gaps.

Phase 5.2: owner Phase 5.1 acceptance 29/29; automatic OTP submission with inline server errors and safe status reconciliation, shared logout button and modal focus management. See docs/phase-5.2-verification.md. Phase 5 remains open.

Phase 5.3: owner verification 51/51 across 5.1 and 5.2; compact logout relocated to hamburger, categories collapsed on menu opening. Final isolated suite 167 passed. See docs/phase-5.3-verification.md for exact evidence and limitations.

Phase 5 scope frozen; owner acceptance 65/65. Final technical continuation: 174 PostgreSQL and two Node coordination tests passed; HTMX transport ordering guard and failure feedback added. See docs/phase-5-final-verification.md for evidence and remaining closure blockers.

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

## Step 111B dependency verification

Django 5.2.20 and Pillow 13.0.0 locked; owner reported clean dependency
audits. Final isolated backend regression: 384 passed. See
`docs/phase-9-stage-3.md` for compatibility evidence and remaining
owner-local browser, accessibility and isolated production rehearsal gates.

## Step 116.7 — CI browser regression correction

See [CI browser regression diagnosis](ci-browser-regression.md) for the tracked
asset investigation, reproducible deferred-initialization defect, portable
clipboard correction, and actual verification. PostgreSQL 385 distinct cases
passed across the original suite and new static HTTP test; JavaScript 3 passed.
Browser collection is 53; managed browser launch remains blocked. Owner-local
browser and Linux CI acceptance remain pending; no Git checkpoint executed.

## AWIM Phase 6 accepted scope

Integrated technical checks passed on the feature branch. Final isolated runs passed 568 non-browser PostgreSQL tests, 90 Chrome tests and 5 JavaScript tests. All 39 original business table projections, 507 media entries and four untracked audits matched the checkpoint. The owner accepted all 42 manual checks without corrections. Live providers were not exercised.

See [acceptance evidence](awim/phase-6-acceptance.md) and [operator guide](awim/phase-6-operational-guide.md).

## Phase 7A

Local implementation and verification recorded in [execution history](awim/phase-7-execution.md). See [acceptance and handoff](awim/phase-7a-acceptance.md) for limits and outstanding sandbox, merchant and hosted gates. No public activation.

The owner accepted all 12 isolated rehearsal checks without corrections. The 16 preparation checks and 668 earlier automated executions remain separate evidence. Phase 7A closes locally. External verification remains pending.

Phase 7A-E passed 202 targeted isolated tests. External sandbox access remains blocked and live operations remain unauthorized. See [provider evidence](awim/phase-7ae-verification.md).

## Phase 8A local product discovery

Local product discovery, staff diagnostics and isolated regression completed. Owner acceptance remains open. See [execution](awim/phase-8-execution.md) for security scan status and [handoff](awim/phase-8.md) for external gates.

## AWIMShop release checkpoint

Development moved to awimshop with a retained rollback volume. Payment initiation uncertainty, concurrency and focused owner checks are covered by the [release record](awim/predeployment.md) and [demo guide](awim/demo.md). Source publication awaits acceptance.
