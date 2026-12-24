# AWIM Online Shop

Local AWIM supports a bilingual [synthetic checkout demo](docs/awim/demo.md). [Pre-deployment verification](docs/awim/predeployment.md) remains open for security review and owner acceptance. No live integrations, deployment or release publication are claimed.

**Historical Green Jewelry MVP acceptance (Step 112).** At that milestone, Phases 0–9 implementation and local acceptance were complete, and the final owner Git checkpoint was pending. See [final acceptance](docs/final-acceptance.md), [deployment runbook](docs/deployment-runbook.md) and [development rules](AGENTS.md). Historical milestone records below retain their original evidence, not current status.

## Local setup

GitHub repository: [samansmd94/AWIM_onlineshop](https://github.com/samansmd94/AWIM_onlineshop).

For the existing accepted development installation, confirm that volume `awimshop_postgres_data` exists, then run `docker compose up -d --wait db` and `uv run --locked manage.py runserver 127.0.0.1:8000`. The steps below are for fresh setup; do not recreate the existing database, overwrite its .env, or regenerate secrets.

The owner verified Python 3.14.7, Django 5.2.20 LTS, Pillow 13.0.0, uv 0.13.9, Node.js 24.22.3, npm 11.19.1, Tailwind CSS 4.3.5, and PostgreSQL 17.12 through Docker Compose. The npm lockfile pins Fontsource Variable Vazirmatn 5.3.0.

1. Open Docker Desktop and run `docker info` in your own terminal. If the socket is denied in a managed session, run Docker commands in your normal terminal with the Desktop context.
2. Run `git init` from the project directory if Git metadata is absent.
3. Copy `.env.example` to `.env`. Set a local PostgreSQL password and Django secret. Generate the Django secret after the Python environment is installed using the command below.
4. Install from the supplied lockfiles. Generate the Django secret locally and put it in `.env` before running the Django commands.

```sh
uv sync --locked
uv run --locked python -c 'import secrets; print(secrets.token_urlsafe(64))'
npm ci
npm run build
docker compose up -d --wait db
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked python manage.py migrate
uv run --locked python manage.py createsuperuser
uv run --locked python manage.py runserver
```

Enter `09123456789` or another domestic Iranian mobile number when creating a local superuser. Account forms accept domestic, `+98`, and `0098` formats with ASCII, Persian, or Arabic digits and ordinary spaces. The stored identifier always uses `09xxxxxxxxx`, with 11 ASCII digits. On an existing installation, `manage.py migrate` converts legacy staff numbers and preserves their passwords and permissions. The local Compose database binds to loopback. Keep the existing volume intact when restarting.

## Verification

Run the checks from the actual repository root. See [the development workflow](AGENTS.md) for phase approval and reporting rules. pytest-django creates a PostgreSQL test database. Use a separately named fresh development database if first-migration verification is needed.

```sh
uv lock --check --offline
uv run --locked ruff check .
uv run --locked ruff format --check .
npm run build
uv run --locked python manage.py check
uv run --locked python manage.py makemigrations --check --dry-run
docker compose config --quiet
docker compose ps
uv run --locked python manage.py shell -c 'from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("SELECT 1")
    print(cursor.fetchone())'
uv run --locked python manage.py showmigrations --plan
uv run --locked pytest -q
```

If the managed session blocks local PostgreSQL or Docker, use the normal local terminal for the affected checks. The command `uv run --locked pytest -q -m 'not django_db'` runs the database-independent subset.

The Git ignore rules cover local environment files and variants, backups and dumps in the designated local directories or under the covered root-level names, root-level patch and diff exports, and generated assets. Approved secret-free templates such as `.env.example` and `.env.<environment>.example` remain eligible for tracking.

Open [the local homepage](http://127.0.0.1:8000/) on narrow and wide viewports. Check RTL, keyboard focus, the skip link, and loading of the compiled stylesheet and local Vazirmatn font. Visit [local admin](http://127.0.0.1:8000/admin/), sign in with the staff phone and password, and verify the admin branding (مدیریت پنل ادمین), dashboard heading (داشبورد مدیریت), and the کاربران link under حساب‌های کاربری.

Production settings read secrets from the process environment. Proxy, CSP, HSTS, production media, and hosting decisions are deployment work.

## Phase 2.1 local verification

Open Docker Desktop. The checks below use the existing PostgreSQL database and its separate pytest test database.

```sh
docker compose up -d --wait db
uv run --locked python manage.py migrate --plan
uv run --locked python manage.py migrate
uv run --locked python manage.py showmigrations accounts shipping
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked python manage.py shell -c 'from apps.shipping.models import Province, City; print("Provinces:", Province.objects.count(), "Cities:", City.objects.count())'
uv run --locked python manage.py load_sample_geography
uv run --locked python manage.py cleanup_otp --dry-run
uv run --locked pytest -q
npm run build
uv run --locked python manage.py runserver
```

Generate a separate `OTP_DIGEST_SECRET` with `uv run --locked python -c 'import secrets; print(secrets.token_urlsafe(64))'`. Set it in the production process environment alongside the Django secret. In local development a missing or example value uses the Django secret. Rotating the OTP key invalidates outstanding codes. Run `uv run --locked python manage.py cleanup_otp --dry-run` to preview cleanup. Run the same command without `--dry-run` to purge expired challenges and old failures using the seven-day default retention window. Lock scope rows stay in place to coordinate concurrent operations.

Browser checklist:

1. At desktop and mobile widths, open the sign-in page and verify that `/static/generated/store.css` and the Vazirmatn fonts return HTTP 200 in the Network panel. Check visible input borders, keyboard focus, required indicators, Persian RTL, and storefront navigation.
2. Enter a new customer mobile and paste a Persian or Arabic-digit code from the development terminal. Confirm landing at the homepage and optional profile editing through the account dashboard. Test valid return paths, an external return URL, expired and wrong codes, and resend cooldown.
3. In the same browser, sign in with a staff or superuser mobile via storefront OTP. Confirm that admin still prompts for a password. Sign in to admin and verify both contexts stay active. Log out of admin and confirm the storefront stays signed in. Log into admin again and log out of the storefront, then confirm admin stays active. Also test password login first with the storefront signed out.
4. Create two addresses. Change provinces and verify city options reset, then check edit preselection, validation feedback, default switching, deletion confirmation and promotion of the remaining default. Test the “نمایش شهرهای استان” button with JavaScript disabled. Use a second customer to confirm owner-only address access.
5. Existing shared-session cookies from Phase 2 are ignored. Sign in again in each context after deploying Phase 2.1. No existing session rows or user records need to be removed.

## Phase 2.2 local acceptance

From the repository root, with the development PostgreSQL service running:

```sh
docker compose up -d --wait db
uv run --locked python manage.py migrate --plan
uv run --locked python manage.py migrate
uv run --locked python manage.py showmigrations accounts shipping
uv run --locked python manage.py makemigrations --check --dry-run
uv run --locked pytest -q
npm run build
uv run --locked python manage.py runserver
```

If OTP issuance is restricted, run
`uv run --locked python manage.py otp_status --remote-address 127.0.0.1`
in an interactive terminal and enter the mobile at the hidden prompt. Use the
server-observed remote address (`::1` for IPv6 loopback when applicable). Run
while the restriction is active. The command reports counts, times, and the
latest challenge state without sending an SMS or changing records.

For a read-only postal-format audit, run:

```sh
uv run --locked python manage.py shell -c 'from apps.accounts.models import Address; print("Invalid postal codes:", Address.objects.exclude(postal_code__regex=r"^[0-9]{10}$").count())'
```

1. Request and verify a storefront OTP for an active superuser. Confirm admin
   still requires its own password sign-in. Keep both sessions open afterward.
2. Trigger logout. Cancel and press Escape in separate attempts. Confirm focus
   returns to logout and both sessions stay signed in. Confirm logout and
   check that the storefront shows the Persian success toast once and admin
   stays signed in. Repeat the confirmation flow with JavaScript disabled.
3. Sign in again immediately within the hourly limits. Start a separate
   incomplete challenge and retry from another browser session. Confirm the
   Persian wait time and that retry becomes available after cooldown.
4. Check city changes, the no-JavaScript refresh button, and the recovery
   control after a failed city request. Create and edit addresses using
   Persian and Arabic digits and a leading zero. Reject spaced or malformed
   postal codes. Check successful account-action toasts and dismissal.

See the [remaining production and later-phase requirements](docs/development-roadmap.md#outstanding-requirements). Phase 3 awaits explicit approval.

## Phase 3.1

For the product-centered workflow, backup commands and manual acceptance, see [Phase 3.1 catalog verification](docs/phase-3.1-verification.md). Phase 3 and Phase 3.1 await final owner acceptance.

## Phase 3.2

The single assigned category is authoritative; legacy extra relationships are retained. Product kind derives from variation configuration, with existing SKU conversions guarded. The refined Persian administration and its verification are recorded in [Phase 3.2 verification](docs/phase-3.2-verification.md). Phase 3 awaits final owner acceptance.

## Phase 3.3

The parent SKU is editable through the locked shared-namespace allocator; simple products share their default variant SKU and variable parent edits preserve variant SKUs. The consolidated variation editor infers dimensions from validated combinations, with pricing and inventory in a separate synchronized section. Existing descriptive specifications remain read-only, and new inline discounts are product-wide while legacy targeted discounts remain unchanged. No new migration or dependency is needed. See [Phase 3.3 verification](docs/phase-3.3-verification.md) for actual checks, limitations and owner acceptance. Phase 3 remains open; Phase 4 is not authorized.

## Phase 3.4

Integrated descriptive attributes, controlled draft-only variation correction/conversion, and permission-checked transactional deletion of eligible catalog products preserve sellable identity and physical media. Additive catalog.0004 introduces durable retired SKU reservations; owner migration pending. See [Phase 3.4 verification](docs/phase-3.4-verification.md) for results, historical fingerprint discrepancy, limitations and acceptance instructions. Phase 3 remains open.

### Final Phase 3.4 closure preparation

The product changelist omits the type column only; internal type and filtering remain. Owner applied catalog.0004 and verified 116 tests; final managed run passed 117 PostgreSQL tests and all technical checks. See [verification](docs/phase-3.4-verification.md) for fresh database preservation evidence, owner checklist status, browser evidence and limitations. Phase 3 awaits formal acceptance and commit; Phase 4 remains unauthorized.

## Phase 4

Phase 3 closed at b0889cf. Phase 4A approved; storefront SSR, discovery and detail implemented with existing catalog rules and shared sage/glass presentation. No cart/payment/review functionality or model changes. Managed 123 PostgreSQL tests passed. See [Phase 4 verification](docs/phase-4-verification.md) for recovery, actual browser and preservation evidence, HTMX registry blocker and outstanding acceptance. Phase 4 remains open; Phase 5 not authorized.


Phase 4.1 refinement: editorial ivory/sage storefront, generated photographic category and hero assets, restrained glass navigation, local HTMX 2.0.8 build integration, and light sage footer. See docs/phase-4.1-verification.md for provenance, actual checks and outstanding owner acceptance. Phase 4 remains open.

## Phase 4 final closure preparation

Phase 4A design, Phase 4 storefront, Phase 4.1 editorial refinement and Phase 4.2 gallery/navigation are complete. Owner acceptance 25/25; five limitations explicitly accepted. Final 129 PostgreSQL tests passed in 6.43 s. Ready for owner-approved commit, not committed; Phase 5 not started. See [final verification](docs/phase-4.2-verification.md).

## Phase 5 shopping implementation

Shopping implementation is in progress: session guest cart, persistent customer cart, saved items and wishlist, with additive migrations and server-authoritative catalog pricing. See `docs/phase-5-design-specification.md` and `docs/phase-5-verification.md` for scope, evidence and outstanding acceptance. Phase 6 is not started.

Continuation: 145 isolated PostgreSQL tests passed; authenticated merge retry and feedback reinitialization implemented. Remaining acceptance and verification gaps are itemized in the Phase 5 verification report.

Cart layout correction: directly served shopping stylesheet, eight cart widths measured, and 154 PostgreSQL regression tests passed. See Phase 5 verification for remaining gaps.

Wishlist and notification continuation: 161 PostgreSQL tests passed; wishlist requires the two pending shopping migrations in the owner database. See Phase 5 verification for browser and static-file evidence.

Phase 5.1: server-resolved automatic variation selection, serialized automatic cart quantities, variant-preserving cart links and shared editorial button styles. See docs/phase-5.1-verification.md for 163-test result, browser evidence and remaining acceptance gaps.

Phase 5.2: owner Phase 5.1 acceptance 29/29; automatic OTP submission with inline server errors and safe status reconciliation, shared logout button and modal focus management. See docs/phase-5.2-verification.md. Phase 5 remains open.

Phase 5.3: owner verification 51/51 across 5.1 and 5.2; compact logout relocated to hamburger, categories collapsed on menu opening. Final isolated suite 167 passed. See docs/phase-5.3-verification.md for exact evidence and limitations.

Phase 5 scope frozen; owner acceptance 65/65. Final technical continuation: 174 PostgreSQL and two Node coordination tests passed; HTMX transport ordering guard and failure feedback added. See docs/phase-5-final-verification.md for evidence and remaining closure blockers.

### Controlled Phase 5 browser tests

Development-only Playwright and pytest-playwright are locked. From the project
root, with the development PostgreSQL service running:

```sh
uv sync --locked
npm run build
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
uv run --locked pytest -q tests --ignore=tests/browser
node --test tests/otp-coordination.test.cjs
```

The browser suite uses pytest-django live_server and an isolated PostgreSQL
test database, temporary media and a mocked OTP sender. Browser binaries and
test output are not source artifacts. See the final verification report for
execution limitations.

The owner-local Chrome channel is supported without a bundled Chromium download. In environments with bundled Chromium installed, omit `--browser-channel chrome`. Browser fixtures initialize transactional PostgreSQL before starting Playwright, and run in-test ORM operations on a synchronous worker.

The controlled suite currently collects 16 cases (15 Chrome interaction cases
and one PostgreSQL/live-server/Playwright driver integration smoke). The latter
can run without a Chrome executable using `pytest -q tests/browser -k live_server_orm`
through `uv run --locked`. See the final verification report for owner-local
failure corrections and outstanding managed browser limitations.

Owner-local verification of the preceding 14-case suite passed in 15.81s; the final 16-case suite passed in 17.14s, including no-JavaScript variable selection and competing clear-cart confirmation.

## Phase 5 formal technical acceptance — 2026-12-04

Phase 5 implementation and technical acceptance are complete; repository commit remains pending owner authorization. Phase 6 is not started. Earlier interim status and test failures above are historical evidence. Owner acceptance: Phase 5.1 29/29, Phase 5.2 22/22, Phase 5.3 14/14 (65/65 combined). All 16 controlled browser cases passed owner-locally in 17.14s, and all seven documented limitations were explicitly accepted. See [final verification](docs/phase-5-final-verification.md) for evidence, limitations and final inventory.

Phase 6 recovery: initial checkout, shipping and reservation implementation saved; 179 PostgreSQL tests passed. Full Step 93 verification and owner acceptance remain pending. See docs/phase-6-verification.md. Phase 7 not started.

Phase 6 scope-freeze continuation: 202 PostgreSQL tests passed; remaining acceptance gaps recorded in docs/phase-6-verification.md. Phase 7 not started.

### Read-only preservation fingerprint

From the repository root, run the following against the configured development database:

```bash
uv run --locked python manage.py shell -c 'import json; from scripts.verification.fingerprint import fingerprint; print(json.dumps(fingerprint(),sort_keys=True,indent=2))'
```

Format gj-preservation-v1: primary-key-ordered rows, deterministic Django JSON encoding and SHA-256; counts and hashes only, no source records. PostgreSQL repeatable-read/read-only transaction; 13 catalog groups (including discount membership), five shopping groups, four account/address/geography groups, referenced image file bytes, missing count and demo count. Pending order/shipping migrations are not required. Store comparison reports outside the repository; this format is not proven compatible with the historical temporary script. Filesystem media reads are not transactional; avoid simultaneous uploads during capture.

### Current Phase 6 status (Step 96)

Phase 6 implementation complete; development migrations applied previously.
The owner accepted Step 95.2 checkout and standard development workflow
(10/10 focused manual checks). Use the owner-controlled server on
127.0.0.1:8000, config.settings.development, awimshop, original media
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
See [Phase 7 verification](docs/phase-7-verification.md) for exact evidence, limitations and checkpoint inventory.

Phase 9 accessibility/performance deferrals remain in force; local acceptance
does not establish commercial payment or production deployment readiness.

For local mock payments, from the repository root with the existing PostgreSQL
service running and payment migrations already applied:

```sh
uv run --locked python manage.py runserver
```

Use the normal development database, original media and terminal OTP delivery.
No merchant credentials are needed. Stop the server with Control+C.

## Phase 8 — historical implementation milestones (Steps 102–105.2)

The following milestones describe their status at execution time; the Step 106 closure below supersedes pending acceptance and migration statements.

Verified-purchase reviews, revision-based moderation, public rating aggregation and customer review history are implemented in the working tree. See `docs/phase-8-verification.md` for policy, migration inventory, verification and outstanding acceptance. At Step 102, Phase 8H and the original database migration remained separately controlled; Phase 7 provider restrictions and Phase 9 quality requirements remain unchanged.

Step 103.1: historical variation and delivered-event dates, alternate purchase eligibility, append-only evidence audit and durable invalidation are implemented. Intermediate isolated PostgreSQL regression: 330 passed; see Phase 8 verification for measured query counts, five pending review migrations and owner-local browser acceptance. Phase 8 remained open at that milestone.

### Step 105.1 — Development payment defaults

Development defaults to mock payments and disabled external network access. Explicit process environment values override local .env values, which override development defaults. Remove any outdated PAYMENT_MODE=disabled local setting if you want the default; explicit disabled remains supported. Sandbox mode is separately configured with PAYMENT_MODE=sandbox and approved credentials; network access remains off unless separately authorized. Production remains disabled and rejects simulated review evidence. Successful mock payments qualify immediately after verification and inventory finalization; delivery is no longer required (Step 105.2). See docs/phase-8-verification.md.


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
See [Phase 8 verification](docs/phase-8-verification.md) for the complete final evidence, scope limitations and inventory.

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

## AWIM Phase 2.2 closure

The owner accepted Stage D and passed all ten manual storefront and admin checks. Stage E verified eight flat categories and zero purchasable products in the original development database. Stage E.1 restored the missing Gifts product. The live catalog has 40 public products, five per department. Stage E.2 corrected the Playwright callback. The owner-local Chrome suite passed all 64 tests in 95.77 seconds. Phase 2.2 is accepted and ready for commit approval. The [Phase 2.2 report](docs/awim/phase-2.2.md#stage-e-closure-verification) records the current verification, migrations, catalog reproduction, proposed commit scope and commercial limitations.

## AWIM Phase 3 shopping experience

The [Phase 3 audit and closure record](docs/awim/phase-3.md) documents the approved shopping features, bounded typo-tolerant search, variable quick view, mobile purchase bar, interactive mini cart, related-product checks and local performance investigation. Final results: 406 isolated PostgreSQL tests, 66 owner-local Chrome tests and four JavaScript tests passed. All fifteen owner acceptance checks passed. Phase 3 is accepted and ready for commit approval. The development assortment remains noncommercial.

### AWIM Phase 3.3 internationalization

AWIM uses Persian by default with English gettext source messages across the application UI. Central catalogs are in `locale/fa/LC_MESSAGES/`. Commit the reviewed PO and compiled MO files together. See [Phase 3.3](docs/awim/phase-3.3.md) for catalog maintenance, catalog statistics, metadata migration review, and owner-local verification. The original development database has not been migrated for this stage.

### AWIM Phase 4 — launch readiness and bilingual storefront

See [AWIM Phase 4](docs/awim/phase-4.md) for the accelerated single-vendor launch roadmap, optional English catalog content, language selection, verification and migration rollout instructions. Persian is the default, with English available through an explicit storefront choice. Commercial rules and Toman pricing are shared.

Phase 4.4 closure: owner visual acceptance and all 505 complete-suite regression executions passed (419 PostgreSQL, 81 Chrome, five JavaScript). Catalog.0008 is applied and preservation verified. The owner-built production image is retained and isolated image runtime verification passed. Phase 4.5 has zero outstanding technical verification blockers and awaits scoped commit authorization. Full production deployment is a later phase. See the [final closure record](docs/awim/phase-4.md#phase-44--final-closure-and-commit-preparation). Phase 5 requires separate authorization.
