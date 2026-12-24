# Deployment preparation — Stage 3

Do not promote the demo or unapproved image candidates. Use the [deployment checklist](awim/deployment-checklist.md) and [verification record](awim/predeployment.md).
This is a noncommercial local rehearsal configuration, not a public deployment.
No domain, merchant, SMS provider, certificate, public indexing or HSTS activation
is authorized. The original compose.yaml and ordinary development entry point
are unmodified. Do not run the production rehearsal against original data.

## Isolated rehearsal (owner-local, accepted at Step 112)
The owner successfully completed the isolated rehearsal (project gj-stage3-1796977521). See [final acceptance](final-acceptance.md) for actual results. Commands below are preserved for future authorized isolated rehearsals only; do not rerun now.

Prerequisites: Docker daemon, Compose, network access to image/package registries,
OpenSSL, free loopback ports 8080 and 8443. The owner resolved the Django 5.2.20
and Pillow 13.0.0 security updates and reported clean runtime Python,
Gunicorn and npm audits in Step 111B. Reaudit only if dependencies change
or at the eventual release gate.
From the repository root, use a fresh project name and fresh directory; never
reuse an existing project or volume blindly. Example commands (zsh):

```sh
umask 077
export GJ_STAGE3_CERT_DIR="$(mktemp -d /tmp/gj-stage3-certs.XXXXXX)"
export GJ_STAGE3_DB_PASSWORD="$(openssl rand -hex 32)"
export GJ_STAGE3_SECRET="$(openssl rand -hex 48)"
export GJ_STAGE3_OTP_SECRET="$(openssl rand -hex 32)"
openssl req -x509 -newkey rsa:2048 -nodes -days 2 \
  -keyout "$GJ_STAGE3_CERT_DIR/key.pem" -out "$GJ_STAGE3_CERT_DIR/cert.pem" \
  -subj /CN=localhost -addext 'subjectAltName=DNS:localhost'
export GJ_STAGE3_PROJECT="gj-stage3-$(date +%s)"
gj() { docker compose --env-file /dev/null -p "$GJ_STAGE3_PROJECT" -f compose.production.yaml "$@"; }
gj config --quiet
gj build
gj up -d db
gj run --rm app python manage.py migrate --plan
gj run --rm app python manage.py migrate
gj run --rm app python manage.py collectstatic --noinput
gj up -d app nginx
gj ps
curl --cacert "$GJ_STAGE3_CERT_DIR/cert.pem" https://localhost:8443/health/ready/
curl -I http://localhost:8080/
curl --cacert "$GJ_STAGE3_CERT_DIR/cert.pem" -I https://localhost:8443/
curl --cacert "$GJ_STAGE3_CERT_DIR/cert.pem" -I -H 'X-Forwarded-Proto: http' https://localhost:8443/
curl --cacert "$GJ_STAGE3_CERT_DIR/cert.pem" -I https://localhost:8443/static/generated/store.css
gj exec app python manage.py check --deploy
gj exec app python -c 'import django, PIL, gunicorn, os; print(django.get_version(), PIL.__version__, gunicorn.__version__, os.getuid())'
gj exec app python -c 'from PIL import Image; Image.new("RGB",(16,16),"green").save("/app/media/stage3-rehearsal.webp","WEBP")'
curl --cacert "$GJ_STAGE3_CERT_DIR/cert.pem" -I https://localhost:8443/media/stage3-rehearsal.webp
gj restart app nginx
gj ps
curl --cacert "$GJ_STAGE3_CERT_DIR/cert.pem" https://localhost:8443/health/ready/
curl --cacert "$GJ_STAGE3_CERT_DIR/cert.pem" -I https://localhost:8443/media/stage3-rehearsal.webp
gj stop
```

Expected: fresh isolated migrations, readiness 200, HTTP 308 to HTTPS, HTTPS
no redirect loop even with spoofed forwarding header, static 200, noindex and
no-store on Django HTML, one intentional HSTS warning. Inspect healthy service
status, versions 5.2.20/13.0.0/27.0.1 and app UID 10001, absence of published app/db ports, socket permissions
and media serving from a synthetic uploaded image. Test missing/invalid Host,
secure session/CSRF behavior, readiness unavailable on isolated DB outage
and recovery. Stop only this project; preserve volumes, do not run down -v.
Do not use curl -k as evidence of certificate validation. Local trust only;
never reuse rehearsal credentials or certificates for public hosting.

## Architecture and configuration
Nginx terminates HTTPS and serves static assets and allowlisted image media
with nosniff. Gunicorn sync WSGI workers bind only to a shared Unix socket,
not TCP. PostgreSQL is on a private internal network accessible only to app.
Nginx replaces Host and forwarding headers; opt-in Django trust is only for
this socket architecture. No shared page cache. App runs non-root; Nginx
worker joins socket group. Worker count/timeouts are tuning defaults, not capacity
claims. Use separate persistent volumes, monitor permissions and disk usage.
Production actual infrastructure needs approved domain, cert renewal,
origin/hosts, firewall, pinned image digests and TLS/proxy validation. Keep HSTS
zero until verified; no preload or includeSubDomains. Production secret values
are explicit environment values, never image layers. The Dockerfile installs
locked app dependencies plus a separate hash-pinned Gunicorn/packaging wheel
requirements file, because the package registry was inaccessible for uv lock
resolution. Verify installation and compatibility in rehearsal. Django and Pillow are updated in uv.lock; Step 111B tightened the Django
minimum without changing the resolved packages. Base image tags are not immutable digests; pin verified
digests before actual launch. Do not enable public indexing until authorized.

## Operations
Use a dedicated restricted operator account and external secret manager or
protected environment file for actual hosting. Monitor liveness/readiness,
5xx rates, latency, PostgreSQL availability/connections and disk/media space.
Nginx access logging is off for rehearsal to avoid query-string exposure;
configure sanitized request IDs, status and route labels before launch.
Do not log raw URLs/query strings, OTPs, session identifiers, mobile numbers,
payment references or provider bodies. Django error logs require restricted
access and sanitization review. Alert on repeated authentication failure counts,
reconciliation-required payment state, stock discrepancy, backup errors and
health failure. Do not automatically retry unknown payments or manually alter
financial records; use existing reconciliation workflow and escalate to operator.
Future SMS provider integration requires authoritative API contract, credentials,
timeout/retry and delivery semantics, rate-limit and privacy review; existing
OTP issue path fails closed unless development console is enabled.

Recommended maintenance (not activated): expire_orders every minute or five
minutes after dry-run review; cleanup_otp daily with retained security-window
data; inspect reconciliation queue daily and on alerts; backups daily plus
before changes; rotate restricted logs according to approved retention. Use
existing commands, not Redis/Celery. Review read-only queue counts and never
release uncertain payments by manually changing database records.

## Backup and recovery
Before actual migrations: protected pg_dump custom format plus consistent media
snapshot while writes are paused or coordinated, record timestamp, app revision,
migration state and SHA-256 manifest. Encrypt and store off-host with least
privilege, test restoration only into a fresh isolated database/volume and media
directory. Verify dump via pg_restore --list, restore into a freshly provisioned
database with --exit-on-error, verify migrations, representative row counts and
business invariants, compare sample media hashes, test representative storefront
and admin journeys. Do not overwrite existing backups or restore DBs. Existing
Phase 8 rehearsals remain historical; no new restoration claimed. Recommend
daily backup, 7 daily/4 weekly/6 monthly copies, RPO 24h and RTO 4h as proposed
targets only; measure and approve before launch. Roll back by reverting app
image if schema compatible; otherwise use reviewed reverse migration or restore
to new database after preserving current evidence, with business approval.
Never restore over original data during rehearsal.

## Commercial launch checklist (separately authorized)
- Resolve dependency security findings and final regression.
- Confirm HSTS/proxy, runtime, backup recovery and monitoring.
- Approve domain, DNS, certificates, public origin, hosting and indexing.
- Verify real Zarinpal sandbox and provider minimum amount; handle ambiguous
  provider results conservatively; explicitly authorize commercial payment.
- Approve SMS provider and external delivery testing; no console fallback.
- Real shipping configuration, merchandise photography and legal/privacy/returns
  approval; operational ownership and incident procedure.

## AWIM Phase 3.3 translation assets

The application runtime image copies `locale/fa/LC_MESSAGES/` with the reviewed `django.po`, `djangojs.po` and compiled MO files. Validate and regenerate both compiled catalogs before build using the [Phase 3.3 workflow](awim/phase-3.3.md). CI verifies the compiled artifacts before running tests. Production runtime does not need gettext tools or writable translation files; catalog changes are released with source and require a worker restart. The metadata migration rollout against development requires separate owner authorization. The current managed session could not access the Docker daemon; build-only verification remains owner-local.


## Current AWIM production-readiness checkpoint — Phase 5.6 (2026-12-21)

The prior Green Jewelry MVP rehearsal and historical requirements above retain their original scope. The current [AWIM roadmap and mandatory Phase 7.1–7.8 gates](development-roadmap.md#mandatory-phase-7-gates) supersede earlier numbering for future release work. Current [Phase 5 closure](awim/phase-5.md) establishes application-side Kavenegar and Zarinpal integration, simulated commercial lifecycle, reviewed development migration rollout, shipping rules and owner-local browser acceptance. No provider has been activated, no real OTP delivery/payment/settlement verified, and no commercial shipping policy approved. Existing approved isolated production runtime evidence is Phase 5.3 (providers disabled, no DB connection), and actual private IPv4 proxy evidence is Phase 5.2. The production image must be built and verified again for the final deployment candidate in Phase 7, with approved deployment architecture, real domain/HTTPS and controlled provider egress; isolated build/runtime success is not a deployment rehearsal.

Production defaults disable payment/SMS, external provider networking and indexing. Mock payments/console SMS prohibited in production; test-review evidence excluded using both application policy and database session setting. Configuration variables are documented with placeholders in `.env.example` and Phase 5; authorized eligible account holders configure secrets privately through approved environment injection only when separately authorized. Do not copy credentials into logs, source control or chat. Merchant binding is immutable; ambiguous requests/verification remain blocked until authoritative evidence resolves them; never invent verified payment or retry uncertain requests. Operator reconciliation, manual tracking and approved shipping use existing commands/admin. Configure scheduled `expire_orders`, `cleanup_otp`, alerting for unresolved attempts, health checks, incident ownership and private scheduled backups with a complete isolated restore rehearsal. The production network and live provider acceptance gates (7.3–7.5) remain mandatory, including actual merchant settlement verification by the eligible authorized account holder. No public activation or deployment authorized here.

## AWIM Phase 6 accepted scope

Before a separately authorized release, back up PostgreSQL, media and Admin history together. Verify restorability and inspect the migration plan. Preserve SKU retirement and new audit tables. Do not reverse migrations containing business history without a reviewed data recovery plan. Compile translations and assets, check secure hosts, HTTPS, CSRF, email and provider secrets, and rehearse purchase suspension with pending callbacks. Keep real provider checks and deployment in Phase 7. Permission assignment is a separate operator task.

See [acceptance evidence](awim/phase-6-acceptance.md) and [operator guide](awim/phase-6-operational-guide.md).

### Phase 7 entry gates

Phase 6 owner acceptance grants no deployment authority. Obtain a separate decision on hosting region and provider, domain and DNS control, operating budget, responsible staff, backup recovery objectives, provider onboarding and test window. Prepare isolated production compute, PostgreSQL, durable media, immutable static assets, reverse proxy and monitored HTTPS certificate renewal. Restrict network access, verify trusted hosts and origins, secure cookie flags, staff permissions, production-only secrets, log redaction and disabled mock modes.

Restore encrypted database and media backups into isolation and verify consistency before cutover. Agree on rollback, escalation and recovery procedures. Monitor availability, response latency, database health, storage, certificate expiry, failed authentication, SMS failures, pending payment ages, duplicate callbacks and inventory errors. Recheck security and realistic concurrent search, checkout and admin performance on target infrastructure.

Under separate authorization, verify live Kavenegar template approval, delivery, expiry, throttling and failure handling. Verify live Zarinpal merchant binding, amount conversion, HTTPS callback, retries, timeouts, reconciliation and exactly-once stock consumption. Obtain evidence before commercial activation. Torob integration remains Phase 8. Actual suppliers, product data, prices, inventory, final customer policies and public launch remain Phase 9.

## Phase 7A operator entry point

Use the [isolated release guide](awim/production-configuration.md) with [recovery procedures](awim/backup-restoration.md) and [approval gates](awim/provider-verification.md). The earlier Stage 3 rehearsal is separate. Never reuse development credentials, business data, volumes or media. The local profile rejects live activation. Follow the [owner checklist](awim/phase-7a-acceptance.md) before considering 7B.

At owner acceptance the temporary administrator was disabled. Preserve the isolated volumes and backups. Obtain separate authorization before any external provider operation or hosted deployment. Review [outstanding requirements](awim/phase-7a-acceptance.md#evidence-boundaries-and-remaining-requirements) before planning activation.

## Phase 8A local product discovery

Leave AWIM_TOROB_MODE unset or disabled. Only isolated verification may select local. No pull route or proxy exception is configured. Reject external mode. Never publish test URLs, verification keys or fixture media. Review [hosted gates](awim/phase-8.md) before any deployment.

## AWIMShop current development and release inputs

Development uses Compose project awimshop, database and owner awimshop, container awimshop-db-1 and volume awimshop_postgres_data. Keep POSTGRES_PASSWORD private. After verifying the existing volume is present use docker compose up -d --wait db. To back up in a private directory outside the repository use

```sh
umask 077
backup=$(mktemp -d "$HOME/awimshop-backup.XXXXXX")
docker compose exec -T db pg_dump -U awimshop -Fc awimshop > "$backup/awimshop.dump"
docker compose exec -T db pg_dumpall -U awimshop --globals-only > "$backup/globals.sql"
docker compose exec -T db pg_restore --file=/dev/null < "$backup/awimshop.dump"
```

The pre-switch cold volume remains stopped under greenjewelry-onlineshopproject_postgres_data. Do not mount it into an active cluster or remove it. Rollback requires stopping writers and the new cluster, retaining post-switch writes and restoring matching prior code and private environment before starting the original container. Reconcile any subsequent data before switching. Never run both on 5432. Historical Stage 3 commands and DB trigger names retain their original identifiers.

For new isolated release rehearsals build the three targets below. Explicitly select these images in the private compose.awim.yaml environment with AWIM_IMAGE, AWIMSHOP_DB_IMAGE and AWIMSHOP_PROXY_IMAGE respectively. Do not recreate existing rehearsals. Defaults for older environments are unchanged. Resolve and pin reviewed immutable images before hosting. Package repositories and base tags can change. Direct PostgreSQL sessions are required for verification advisory locks. Transaction pooling is unsupported.

```sh
docker build -f deploy/release/Dockerfile -t awimshop:app .
docker build -f deploy/release/patch.Dockerfile --target database -t awimshop:database .
docker build -f deploy/release/patch.Dockerfile --target proxy -t awimshop:proxy .
```
