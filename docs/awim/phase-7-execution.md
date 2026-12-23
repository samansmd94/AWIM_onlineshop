# Phase 7A execution

Owner authorized local engineering sections 1–59 only. Source is attachment 5fb9a57e-7087-4b7f-8027-6d2e812c0ce6, Pasted text.txt. No public networking, live SMS, real transactions, DNS, provisioning, push, merge, tag or 7B–9. Use isolated volumes and temporary media. Candidate domains awim.ir, www.awim.ir, awim.shop, www.awim.shop and staging.awim.ir are unconfirmed. IranServer is a candidate only.

## 7A.1 readiness audit

Branch feature/v2-motion-marketplace, expected origin and afaf3710cd304410110d9ace092064a41fe65444 verified. Reviewed AGENTS.md, Docker 29.8.0, Dockerfiles, Stage 3 Compose, settings, templates, dependencies, health, deployment runbook and service boundaries. See phase-7.md. Files at this checkpoint are phase-7.md and phase-7-execution.md. Historical 663 executions and 42 owner checks are Phase 6 evidence only.

Read-only repeatable-read green_jewelry cluster 7714222304223326245. Original 39-table SHA256 2fe439c8570b83268e23c6797375265bc3028e2820ce7572f9bf9922f5b20230. 507 media SHA256 99f5b5832cbcb0a4d7bbbee498b420e90bb3b293fe1aa536c2157f6bdf9f477e. Six new tables empty, 8 active roots, 39 published, 5 archived, 0 draft, 44 parents, none selling, 27 variants, 45 images. #303 published disabled preview and #305 absent. Orders/items/attempts/reservations/history 17/18/16/18/41. Four historical audit SHA1 values matched phase-6-execution.md. Recheck before commits. No development writes.

Next 7A.2 deployment package, 7A.3 security, 7A.4 isolated verification, 5–7 provider and purchase evidence, 8 recovery, 9 monitoring, 10 full verification, 11 handoff. Resolve full checkpoint hashes via git log and record at the next update.

## Continuation after 7A.1

Verified local audit checkpoint 357d53e120e67a606ec2927d276c64dcf09a6c3d on feature/v2-motion-marketplace, parent afaf3710cd304410110d9ace092064a41fe65444. Only the two audit documents were committed. The index was empty and only the four protected historical audits were untracked. Include this continuation note in the next scoped checkpoint.

Resume at 7A.2. Read AGENTS.md, the Phase 7A master authorization (attachment 5fb9a57e-7087-4b7f-8027-6d2e812c0ce6), this log and phase-7.md. Check HEAD, working tree and preservation baseline. Preserve the Stage 3 rehearsal and start the portable deployment package with a separate non-superuser application role. Use isolated volumes and loopback only. No deployment, real provider calls or development data changes. Keep external approval gates pending. Stages 7A.2 through 7A.11 remain open.

## 7A.2 deployment package

Owner accepted 7A.1. Added compose.awim.yaml, deploy/release/{Dockerfile,init.sql,grants.sql,verify.sql,nginx.conf.in}, production-configuration.md and this log. See production-configuration.md for executed build, Compose, SQL and HTTPS commands. Isolated project awim7a357d53e, image awim-local:7a2. Fresh migration exited 0, 475 static files collected. Disabled the unused Gunicorn control socket after a read-only filesystem error. Repeated migration succeeded, recreated app started cleanly. Django check and migrate --check passed. SQL privilege checks and rolled-back session CRUD passed. Verified schema tables owned by awim_owner, runtime non-superuser, five named history guards enabled. HTTPS readiness and Admin CSS succeeded, HTTP returned 308. Stage 3 unchanged. No external operations. Original database identity, business and media digests and audit hashes matched. Next 7A.3 configuration validation and restricted staging.

7A.2 checkpoint 2b1823a766267d37c2ce272ce796be571e1086a2.

## 7A.3 security configuration

Updated compose.awim.yaml, deploy/release/nginx.conf.in, production-configuration.md and this log. Added deploy/release/{preflight.py,environment.example,proxy.sh}. docker compose config -q and up -d --wait succeeded. Separate awimstage357d53e staging.test stack on loopback 19443 with independent ephemeral credentials and volumes returned 401 for anonymous root, Admin, media, static and payment callback via curl, 200 for authenticated readiness. Staging stopped. Local invalid Host 421, Admin login HEAD 200 with DENY, nosniff, same-origin and noindex. Seven rapid tokenless POSTs returned six 403 and one 429. Three validate runs rejected live profile, local host mismatch and weak secret. uv run --locked ruff check and format --check deploy/release passed. In-container manage.py check --deploy reported security.W004 (HSTS pending hosted TLS). Full security regression remains open for 7A.10. Baseline digests unchanged. Next 7A.4 isolated verification fixtures.

7A.3 checkpoint 102a1a581ea62a45661dd94cfb61bb1458787685.

## 7A.4 isolated verification

Added deploy/release/fixtures.py and updated production-configuration.md and this log. See guide for command. First guard encountered 43 migration categories, then checkout rejected an incomplete synthetic customer. Corrected baseline guard and fixture verification timestamp. Two orphan test images retained on isolated uploads volume after rollback. Final seed succeeded, rerun rejected populated storage. SQL verified test-only ready and verified attempts, stock 5 and 4, three simulated events. Four files on rehearsal volume. HTTPS root passed. Ruff check and formatting passed. No provider network calls. Development baseline rechecked. Next 7A.5 official documentation and isolated SMS tests.

7A.4 checkpoint 5878608b5864948fabf05a668f696382456ac71f.

## 7A.5 Kavenegar

Reviewed official REST reference, apps/notifications/sms.py, config/settings/sms.py and apps/accounts/otp.py. Added provider-verification.md and tests/test_kavenegar.py cases for HTTP 429 and template errors 424/432. Isolated PostgreSQL 17 container awim7atest357d53e loopback 15487, temporary isolated_settings importing testing with temporary MEDIA_ROOT. uv run --locked pytest -q tests/test_kavenegar.py tests/test_customer_accounts.py tests/test_mobile.py --tb=short passed 139 in 2.90s, no failures or skips. Simulations only. Live account/template approval and actual delivery pending. Baseline preserved. Next 7A.6.

7A.5 checkpoint 2e620d3c0b49841b7f12149c955b9f3637d8e716.

## 7A.6 payment verification readiness

Reviewed official SDKs and local gateway/transport, callback, service, evidence and adapter. Updated provider-verification.md and tests/test_payments.py plus this log. Isolated uv run --locked pytest -q tests/test_zarinpal*.py tests/test_payment*.py tests/test_commercial_history.py --tb=short passed 84 in 5.00s before and 84 in 5.04s after adding sandbox cancellation, timeout, mismatched amount, reconciliation, duplicate history and commercial exclusion assertions. Overlapping simulated runs. No network sandbox or live acceptance. Preserved baseline. Next 7A.7.

7A.6 checkpoint 9a80d80e7c0c45e12cda5e5c4edd0b17aaae7399.

## 7A.7 connected checkout

Extended tests/test_commercial_purchase.py for HTTPS forwarding, both sale movements, simulated notification and sales totals. Isolated PostgreSQL with temporary Django secrets, testserver origin and temporary media. uv run --locked pytest --ds=config.settings.production -q tests/test_commercial_purchase.py::test_connected_commercial_purchase --tb=short passed Persian and English in 2.53s (2 tests). Used Django client, production settings and intercepted HTTPS transports. Browsing, cart, OTP, shipping, checkout, callback replay, English timeout/reconciliation, confirmation, fulfillment and delivery exercised. No real providers. Overlapping failure/race suite uv run --locked pytest -q tests/test_commercial_purchase.py tests/test_operations.py tests/test_orders.py tests/test_store_settings.py tests/test_payments.py tests/test_zarinpal_production.py tests/test_customer_accounts.py --tb=short passed 186 in 13.40s. No failures or skips. Baseline rechecked. Next 7A.8 backup and recovery.

7A.7 checkpoint 0387defaa8759701aee7b46eb8e46c2d9e082424.

## 7A.8 recovery

Added deploy/release/recovery.sh, retention.py and backup-restoration.md. See guide for commands. Isolated backup 20261222T180859Z completed in 1.457s. Restored to new awimrestore357d53ea in 25.308s. SHA256SUMS, inventory comparison, migration check, runtime verification, validated FKs, linked verified payment, sale movement, both linked images and HTTPS readiness passed. Four isolated files including two earlier orphan candidates. Applied one-worker override, confirmed value 1, removed override by running base Compose up -d --wait --no-deps app, HTTPS readiness passed. Retention reported keep. Ruff passed. Full local snapshots, external deduplication and off-site encryption unverified. No development writes. Next 7A.9.

7A.8 checkpoint 4bd32d8581c96485e4bf992692d65f2cf73218cd.

## 7A.9 operations

Updated compose.awim.yaml, config/settings/production.py, apps/accounts/otp.py, apps/payments/services.py, deploy/release/nginx.conf.in and production-configuration.md. Added config/operations.py, deploy/release/monitor.sh and tests/test_release_events.py. uv run --locked pytest -q tests/test_release_events.py tests/test_stage3.py tests/test_payments.py tests/test_kavenegar.py --tb=short passed 98 in 4.43s. Built awim-local:7a9 with same Dockerfile and restarted rehearsal with startup migration gate. CERT_WARNING_SECONDS=3600 bash deploy/release/monitor.sh passed with short-lived local certificate, no outstanding payment states. HTTPS HEAD readiness 200, correlation matched logs without query marker. Gunicorn dropped HEAD body with a notice. Prefer GET for probes. Hosted alerts pending. Development preservation rechecked. Next 7A.10.

7A.9 checkpoint 6adab3fbbe8dd96ce91ac9875898824c5f13c6fc.

## 7A.10 integrated release evidence

Updated scripts/verification/phase6_performance.py, deploy/release/recovery.sh, backup-restoration.md and this log. Added phase-7a-performance.md for benchmark table and targeted security review. Docker release UID 10001 in both app and proxy. HTTPS GET with django_language=fa and en returned matching Content-Language, product WebP returned 200. Password-based staff login, dashboard, product list and admin index returned expected 302/200 with container Django client inside rolled-back fixture transaction. Restarted proxy and app and verified readiness, both orders and linked media. DEBUG false, trusted origin matched, cookies secure, provider networks off. Deployment check still reports W004 only.

Verification PostgreSQL 17 on loopback 15487 used separate test databases with ephemeral credentials. Temporary module isolated_settings imported config.settings.testing and set MEDIA_ROOT to a private temporary directory. For --ds=config.settings.production supplied temporary independent secrets, testserver allowed host, https://testserver CSRF origin, DJANGO_TRUST_UNIX_PROXY=1 and temporary DJANGO_MEDIA_ROOT. Production settings connected purchase rerun passed both cases in 4.32s. Commands below omit private environment initialization.

~~~sh
POSTGRES_DB=gj_phase6_perf7a uv run --locked pytest --ds=config.settings.production -qs -c pyproject.toml scripts/verification/phase6_performance.py --tb=short
POSTGRES_DB=awim_tests uv run --locked pytest -q --ignore=tests/browser --tb=short
POSTGRES_DB=awim_chrome uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
uv run --locked manage.py check
uv run --locked manage.py makemigrations --check --dry-run
uv run --locked manage.py migrate --check
uv run --locked ruff check
uv run --locked ruff format --check
for f in locale/fa/LC_MESSAGES/*.po; do msgfmt --check "$f" -o /dev/null; done
git diff --check
uv lock --check
npm ci --dry-run --ignore-scripts --offline --no-audit --no-fund
node --test tests/*.cjs
~~~

Benchmark passed 1 in 22.67s. First full suites passed 573 in 81.91s, 90 in 158.60s and 5 in 63.254ms. Docker builds performed locked frontend install and npm run build. Later changed recovery to reuse verified unchanged media. Backup 20261222T181705Z completed in 1.215s and shared prior archive inode. Isolated restore awimrestore357d53eb passed in 26.151s. Rolled back image awim-local:7a9 to awim-local:7a2 and verified readiness on both, then stopped restore project. Django, migration, Ruff, translation, whitespace and lock checks passed with final JS 5 in 58.550458ms (group 2.312s). No code changes to development catalog or schema.

After the backup optimization, PostgreSQL rerun 573 passed in 80.10s. Parallel Chrome rerun 89 passed, 1 failed in 163.00s. test_phase7_mock_payment[chromium-success] timed out after 30s during the initial Playwright click stability wait on the OTP submit button before the login POST. No confirmed application cause. uv run --locked pytest -q tests/browser/test_controlled.py::test_phase7_mock_payment --browser chromium --browser-channel chrome --tb=short passed all four variants in 11.20s. No test expectation or timeout changed.

Serial Chrome rerun passed the OTP case but failed test_awim_department_hero_direction_and_brand[chromium-False-en] at image.decode after viewport resize (89 passed, 1 failed, 155.61s). The picture switches sources at 680px. Added synchronization in tests/browser/test_controlled.py without weakening decoding or responsive checks. The first page.wait_for_function experiment timed out in both JS-disabled cases (2 passed, 2 failed in 69.81s). Replaced it with Playwright currentSrc and complete assertions. uv run --locked pytest -q tests/browser/test_controlled.py::test_awim_department_hero_direction_and_brand --browser chromium --browser-channel chrome --tb=short passed 4 in 11.36s. No storefront changes.

Next full Chrome run passed all hero cases but Chrome displayed ERR_NETWORK_IO_SUSPENDED (computer asleep) in test_product_lifecycle[chromium-1366], 89 passed, 1 failed in 165.51s. Final caffeinate -i uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short passed 90 in 161.42s. Ruff check and format --check passed after test synchronization. Final three suites total 668 executions (573 PostgreSQL, 90 Chrome, 5 JS), zero final failures, skips or deselections. Earlier runs and targeted tests excluded. No new application changes after those checks. Stopped the verification projects and test PostgreSQL, retained local volumes. Original business and media digests, audit hashes and identity rechecked. Next 7A.11 documentation and handoff.

### Reproducing regression isolation

Run from the root using a distinct loopback port if 15487 is already occupied. Never point pytest at development. The example uses a new private work directory, temporary environment and fresh PostgreSQL 17 instance. Keep the environment available until the container is stopped. PostgreSQL must be ready before executing the verification commands. Run suites sequentially to minimize timing interference.

~~~sh
umask 077
trial=$(mktemp -d)
mkdir "$trial/testmedia"
export POSTGRES_PASSWORD=$(openssl rand -hex 48)
export POSTGRES_DB=awim_tests POSTGRES_USER=postgres POSTGRES_PORT=15487 POSTGRES_HOST=127.0.0.1
trial_db="awimtest$(openssl rand -hex 6)"
docker run -d --name "$trial_db" -e POSTGRES_PASSWORD -e POSTGRES_DB -p 127.0.0.1:15487:5432 postgres:17
docker exec "$trial_db" pg_isready -U postgres -d awim_tests
printf '%s\n' 'from config.settings.testing import *' 'from pathlib import Path' \
  'MEDIA_ROOT=Path(__file__).parent / "testmedia"' > "$trial/isolated_settings.py"
export PYTHONPATH="$trial:$PWD" DJANGO_SETTINGS_MODULE=isolated_settings
~~~

For production-settings pytest invocations only, use a subshell with temporary values. Run the benchmark with the earlier explicit POSTGRES_DB override.

~~~sh
(
  export DJANGO_SECRET_KEY=$(openssl rand -hex 48) OTP_DIGEST_SECRET=$(openssl rand -hex 48)
  export DJANGO_ALLOWED_HOSTS=testserver DJANGO_CSRF_TRUSTED_ORIGINS=https://testserver
  export DJANGO_TRUST_UNIX_PROXY=1 DJANGO_MEDIA_ROOT="$trial/testmedia"
  uv run --locked pytest --ds=config.settings.production -q tests/test_commercial_purchase.py::test_connected_commercial_purchase --tb=short
)
~~~

Run the main suites with the commands above. Stop only the newly created test database using docker stop "$trial_db" afterwards and exit the temporary shell. The earlier manage.py check and migration consistency commands were run in the ordinary locked project environment, outside this test shell.

7A.10 checkpoint e5a917129bcae33950ed574f9fda2e9803f1f041.

## 7A.11 pre-deployment handoff

Documentation manifest includes architecture, requirements, decisions, progress, development-roadmap, deployment-runbook, awim/phase-7, awim/phase-7-execution, awim/phase-7a-acceptance and awim/production-configuration (all under docs, Markdown). No executable changes in this checkpoint. Resolve the handoff commit itself with git log -1 --format=%H -- docs/awim/phase-7a-acceptance.md and list every manifest with git log --reverse --format=%H --name-only afaf3710cd304410110d9ace092064a41fe65444..HEAD.

Local evidence complete. Review the matrix, limitations and operator gates in phase-7a-acceptance.md. No live verification, hosting, public exposure, remote Git operations or 7B work. Next action is owner review of local results and separate approval before external operations or Phase 7B. Recheck baseline before any future change.

## Phase 7A local closure

Starting HEAD a6070caec99ec080518165feabcfdba915f5759d on feature/v2-motion-marketplace. Verified all 11 consecutive checkpoints back to afaf3710cd304410110d9ace092064a41fe65444. The final owner decision supersedes the pending review recorded at 7A.11. See [individual results and terminal evidence](phase-7a-acceptance.md#final-owner-results).

- Historical regression evidence, unchanged during documentation closure, was 573 PostgreSQL tests in 80.10 s, 90 Chrome tests in 161.42 s and 5 JavaScript tests in 58.55 ms. Total 668 successful executions, zero final failures, skips or deselections. Both isolated restores passed in 25.308 s and 26.151 s. Application image and configuration rollback passed.
- Separate acceptance preparation passed 16 checks. These covered volume recovery, temporary configuration, HTTPS certificate regeneration, application startup, database startup, runtime privileges, rolled-back permission probe, storefront response, both fixture pages, anonymous Admin rejection, temporary staff authentication, dashboard and order details, payment administration, simulated event counts, fresh backup and monitoring. Dedicated Chrome certificate access was also confirmed. Preparation and manual checks are excluded from regression totals.
- Owner acceptance passed 12/12 without corrections. Fresh closure inspection found one matching temporary staff account and zero active matches. The three services remained healthy and loopback-only at the proxy. The isolated volumes and artifacts were retained.

### Fresh closure verification

A repeatable-read, read-only snapshot of green_jewelry on cluster 7714222304223326245 matched the 7A.1 SHA-256 values for all 39 original business projections and 507 media files. All four historical audit fingerprints matched. Eight active roots, 44 parents (39 published, five archived, zero draft), zero selling-enabled, 27 variants and 45 product images. Product 303 remained published with selling disabled and development preview enabled. Product 305 remained absent. Counts for orders, items, payment attempts, reservations and history were 17, 18, 16, 18 and 41. No unexplained differences or development writes.

The following documentation closure checks passed. No regression suite was rerun.

~~~sh
uv run --locked manage.py check
uv run --locked manage.py makemigrations --check --dry-run
uv run --locked manage.py migrate --check
uv run --locked ruff check
uv run --locked ruff format --check
uv lock --check
npm ci --dry-run --ignore-scripts --offline --no-audit --no-fund
for f in locale/fa/LC_MESSAGES/*.po; do msgfmt --check "$f" -o - | cmp - "${f%.po}.mo"; done
git diff --check
~~~

No further work authorized. The proposed provider checkpoint remains unexecuted. Use git log --format=%H -- docs/awim/phase-7-execution.md to locate the acceptance commit alongside earlier records.

## Phase 7A-E.1–6 independent review

Started at 4cee354a5b6662002e7c75b125845d24b6ed2012. See [dated sources, compatibility review, unsent support drafts and matrices](phase-7ae-verification.md). Both network gates and modes remain disabled in healthy awim7a357d53e with no active temporary administrator. Read-only green_jewelry identity, 39 projections, 507 media and four audit hashes matched closure.

Fresh isolated PostgreSQL 17 project test database on loopback 15489, temporary media and testing settings. Command `uv run --locked pytest -q tests/test_kavenegar.py tests/test_customer_accounts.py tests/test_zarinpal*.py tests/test_payment*.py tests/test_commercial_purchase.py tests/test_operations.py --tb=short` passed 202 in 7.43s. Stopped the separate test container. Provider calls simulated only. Historical 668 executions remain separate. No executable correction justified. External sandbox blocked. No credentials, real sends, payment operations or provider changes. Next consolidate E.7.

## 7A-E.7 consolidation

E.1–6 checkpoint 91676d4204f4c4b8c5ffad683fc718fde254b0c4. Independent review complete. External requirements partially block verification. Resume only after the eligible holder provides redacted official answers. Reassess all sandbox gates before any request. Keep live activity and Phase 7B separate. Resolve this documentation checkpoint with git log -1 --format=%H -- docs/awim/phase-7-execution.md.
