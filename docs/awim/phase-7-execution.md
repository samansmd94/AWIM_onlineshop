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
