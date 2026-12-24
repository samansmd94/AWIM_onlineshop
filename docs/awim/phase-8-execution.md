# Phase 8A execution

Owner authorized sections 1–41 for parallel local engineering only. Start feature/v2-motion-marketplace at c5a4a040a35dc1290811f7445a743f73109a7953, parent 91676d4 above 4cee354. Historical Phase 6 663 executions and 42 owner checks, 7A 668 executions, 16 preparation and 12 manual checks, two restores and both rollbacks, 7A-E 202 overlapping tests remain separate. No hosting, registration, submission, live providers, selling, deployment or remote Git actions.

## 8A.1

Reviewed project instructions, roadmap, architecture, schema, requirements, decisions, progress, deployment runbook and Phase 6 through 7A-E evidence. See torob-integration.md. Read-only green_jewelry cluster 7714222304223326245 matched 39 projections 2fe439c8570b83268e23c6797375265bc3028e2820ce7572f9bf9922f5b20230 and 507 files 99f5b5832cbcb0a4d7bbbee498b420e90bb3b293fe1aa536c2157f6bdf9f477e. Four protected audit hashes matched. Existing awim7a357d53e healthy and untouched. New isolated PostgreSQL 17 awim8c5a4 on loopback 15490, private temporary settings and media. Next implement local signed contract, catalog validation and staff diagnostics. PyJWT crypto dependency prepared for reviewed Ed25519 verification.

Audit checkpoint 4e78f8c2ec3d05a58300c1dcc0ee41c124294ee3 (roadmap, this record and torob-integration.md).

## 8A.2–6

config/settings/base.py rejects modes beyond disabled/local. pyproject.toml and uv.lock add PyJWT with cryptography for maintained Ed25519 JWT verification. apps/catalog/discovery.py evaluates saved data. apps/catalog/torob.py provides an in-process POST handler only, synthetic catalog.test audience and URLs, injected verification key, no public route. No external activation. tests/test_torob.py passed 13 in 3.26s using uv run --locked pytest -q tests/test_torob.py --tb=short. Initial fixture errors (Django username and immutable expiration edit) corrected using mobile staff and clock advancement. Existing SEO retains canonical parent, IRR and query noindex. Next staff inspection, hardening, profiling and regression.

8A.2–6 checkpoint 08bc62d19737397adc942eb783062f610c056ef5.

## 8A.7

apps/catalog/discovery_admin.py config/urls.py locale/fa/LC_MESSAGES/django.mo locale/fa/LC_MESSAGES/django.po templates/admin/catalog/discovery.html templates/admin/catalog/product/change_list.html templates/admin/orders/operations.html tests/test_torob.py and this log. Staff GET diagnostics require catalog.view_product and catalog.view_variant. Local mode validates 25 parents per page on demand. No activation or persistent snapshots. Targeted command above now 14 passed in 3.68s including Persian output, no-store, permission denial and disabled mode. Proceed to profiling and integrated verification.

8A.7 checkpoint 67d1e7bfb120a9e74bb064994d84a2146f579fd5.

## 8A.8–9

Changed scripts/verification/phase6_performance.py and this record. Isolated PostgreSQL 17 on loopback, separate test databases and temporary media. Commands below used a private temporary directory d with isolated_settings importing config.settings.testing and overriding MEDIA_ROOT. No credentials in Git. For fresh setup see phase-8a-acceptance.md.

```sh
set -e
d=/private/tmp/awim8-c5a4
. "$d/db"
export POSTGRES_PASSWORD POSTGRES_HOST=127.0.0.1 POSTGRES_PORT=15490 POSTGRES_USER=postgres POSTGRES_DB=awim8
export PYTHONPATH="$d:$PWD" DJANGO_SETTINGS_MODULE=isolated_settings
export POSTGRES_DB=awim8nonbrowser
time caffeinate -i uv run --locked pytest -q --ignore=tests/browser --tb=short > "$d/nonbrowser" 2>&1 || { tail -12 "$d/nonbrowser"; exit 1; }; tail -2 "$d/nonbrowser"
export POSTGRES_DB=awim8chrome
time caffeinate -i uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short > "$d/chrome" 2>&1 || { tail -12 "$d/chrome"; exit 1; }; tail -2 "$d/chrome"
export POSTGRES_DB=gj_phase6_perf8a DJANGO_SECRET_KEY=$(openssl rand -hex 48) OTP_DIGEST_SECRET=$(openssl rand -hex 48) DJANGO_ALLOWED_HOSTS=testserver DJANGO_CSRF_TRUSTED_ORIGINS=https://testserver DJANGO_TRUST_UNIX_PROXY=1 DJANGO_MEDIA_ROOT="$d/media"
time uv run --locked pytest --ds=config.settings.production -qs -c pyproject.toml scripts/verification/phase6_performance.py --tb=short > "$d/perf" 2>&1 || { tail -12 "$d/perf"; exit 1; }; grep -E "BENCH .* (search|eligibility|cursor100)|RSS|passed" "$d/perf"
```

587 PostgreSQL passed in 89.03s, 90 Chrome passed in 176.35s, zero failures, skips or deselections. The 14 targeted checks overlap. Production-mode benchmark passed separately in 35.75s. Engineering commands in a fresh shell

```sh
set -eo pipefail; uv run --locked manage.py check; uv run --locked manage.py makemigrations --check --dry-run; uv run --locked manage.py migrate --check; uv run --locked ruff check; uv run --locked ruff format --check; uv lock --check; npm ci --dry-run --ignore-scripts --offline --no-audit --no-fund | tail -3; npm run build; node --test tests/*.cjs |tail -9; for f in locale/fa/LC_MESSAGES/*.po; do msgfmt --check "$f" -o - | cmp - "${f%.po}.mo"; done; git diff --check
```

Django checks clean, migration consistency and pending check passed, Ruff lint and format passed (247 files), locks, Tailwind build, translations and whitespace passed. Node 5 passed in 97.168125ms, zero failures or skips. 682 regression executions. With benchmark environment and DJANGO_SETTINGS_MODULE=config.settings.production, uv run --locked manage.py check --deploy returned security.W004 for HSTS pending hosted HTTPS. AWIM_TOROB_MODE=external rejected as intended.

### Local performance

Production Django client, PostgreSQL 17, one warmup then five samples. Cells show median / nearest-rank p95 (sample maximum) ms and median queries. Shared 900px fixture, mixed catalog, variable records without complete attribute values exercise exclusions. Real file diversity, cold caches and hosted capacity remain unmeasured.

|Parents|Broad search|Full inspection|First cursor batch|Process peak bytes|
|---|---|---|---|---|
|100|56.62 / 62.02 Q9|21.66 / 22.51 Q10|22.87 / 33.49 Q12|176324608|
|1000|91.94 / 140.52 Q9|235.86 / 266.82 Q64|22.36 / 23.50 Q12|176324608|
|10000|558.62 / 561.41 Q9|2525.80 / 2590.07 Q604|37.95 / 105.99 Q12|182059008|

Previous search medians 55.62, 119.13 and 623.02ms. No causal improvement claimed. EXPLAIN ANALYZE BUFFERS for four search queries in execution order took 2.236/4.198/0.033/3.825, 7.132/27.527/0.109/14.545 and 64.952/287.692/1.110/145.448ms respectively. At 10k, 90388/140593/328/170921 shared hits, aggregate work with product status, variant product, specification and reservation indexes plus sequential scans including product images. A near-universal search matches most rows. No evidence that adding an index alone would help. Preserve relevance and reassess selective terms and aggregate costs on hosted data. Full inspection adds six queries per 100 parents. Exact page totals and targeted lookups scan eligible offers, so require further budget testing before exposure.

### Preservation

Repeated read-only projection and media check matched both initial digests above. Eight active roots, 44 parents (39 published, five archived, zero draft or sellable), 27 variants, 45 images. Product 303 published, selling off and preview, 305 absent. Orders/items/attempts/reservations/history 17/18/16/18/41. SHA-1 of untracked audit files D10, D7, D8 and D9 respectively 3afeb68b6b50a4162d8afcde5c370b4734af1b24, 85873d460af53f9d89217fafd2b0bf9877d46e95, a0e35db0cd510da3e70442f30c711dd2bc157459, a0e35db0cd510da3e70442f30c711dd2bc157459.

### Dependency review, 2026-12-23 UTC

npm 11.19.1 audit --json returned zero registry advisories. pip-audit 2.10.1 using PyPI reported one advisory for Pillow 13.0.0. No fixed version listed. [Reviewed advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) concerns ImageMath integer arithmetic. git grep -l ImageMath -- '*.py' found no tracked use. Monitor upstream, reassess before release. This is a package finding with no established affected application path. Advisory snapshot timestamps unavailable. Initial runtime-only export confirmed the same result. Combined unhashed export and hashed deployment file failed input validation, then repeated with hashes.

```sh
d=/private/tmp/awim8-c5a4
uv export --locked --no-emit-project -o "$d/all.txt" >/dev/null && uvx pip-audit --disable-pip --no-deps -r "$d/all.txt" -r deploy/requirements-gunicorn.txt >"$d/allaudit" 2>&1; tail -7 "$d/allaudit"
```

8A.8–9 checkpoint e6846cbed08566975e5e3c2ec32fe3bb474f213a.

### Container assessment

docker build -f deploy/release/Dockerfile -t awim-local:8a . succeeded. Image IDs for application, postgres:17 and nginx:stable respectively

- 0c17a8329d732520f064a86ea62a7558b98c12ce44bb6041c34b49bf22d63b98
- 97fb53376be3e4fb1a8a61421daa69dcc3bf2fa39bda3259f5245f9a455af1a9
- 088bc2f2861b61e57216d337d36b6efc308f17946fb3fcbe547e0e809e562e03

Docker Scout 1.24.0 had no confirmed offline database. Trivy 0.77.0 acquired locally. docker run --rm -v awim8trivy:/root/.cache/ aquasec/trivy:latest image --download-db-only stalled at 5.11 of 147.54 MiB. No database freshness or OS vulnerability verdict for any of the three targets. No private image uploaded. Retry with a trusted current scanner and database, inspect severity and fix availability before release. Safe local retry in a fresh shell with sufficient temporary space

```sh
(
set -eu
docker run --rm -v awim8trivy:/root/.cache/ aquasec/trivy:latest image --download-db-only
docker run --rm --network none -v awim8trivy:/root/.cache/ aquasec/trivy:latest --version
for img in postgres:17 nginx:stable awim-local:8a; do
  docker image save "$img" | docker run --rm -i --network none -v awim8trivy:/root/.cache/ --entrypoint sh aquasec/trivy:latest -ec 'cat >/tmp/input.tar && trivy image --skip-db-update --offline-scan --scanners vuln --input /tmp/input.tar'
done
)
```

## 8A.10

Owner review command rehearsed successfully, 14 overlapping tests passed in 3.41s. Stopped the separate awim8c5a4 test container, preserving its storage. All three 7A services remained healthy. Documentation manifest docs/requirements.md docs/architecture.md docs/database-design.md docs/decisions.md docs/progress.md docs/deployment-runbook.md docs/awim/torob-integration.md docs/awim/phase-8.md docs/awim/phase-8a-acceptance.md docs/awim/phase-8-execution.md. Resolve the documentation checkpoint using git log -1 --format=%H -- docs/awim/phase-8a-acceptance.md. Compare git diff --name-status c5a4a040a35dc1290811f7445a743f73109a7953 HEAD. Next retry image scans, review remaining security findings, collect owner checklist results. No Phase 7B, 8B or 9 work authorized.

## Targeted final review 2026-12-24 UTC

Starting checkpoint 56971e0392cb9698757cbdc729bb5b3241dc2a2b. Only tests/test_torob.py and docs/awim/{phase-8,phase-8-execution,phase-8a-acceptance,torob-integration}.md changed. No runtime edits. Historical 682 retained. Fresh disposable PostgreSQL via the acceptance block above its owner session section using pytest -qs instead of -v. Initial 15 passed in 6.91s, final overlapping 15 passed in 6.09s with required claims, malformed token and version tests. No failures, skips or deselections. Complete cursor walks for 0/1/100/101/305 offers took 4.09/6.12/18.39/27.06/102.80ms once each with exact expected order. Previous five-sample timings remain preliminary. Checks passed

```sh
set -e
uv run --locked ruff check
uv run --locked ruff format --check
uv run --locked manage.py check
uv run --locked manage.py makemigrations --check --dry-run
uv run --locked manage.py migrate --check
uv lock --check
npm ci --dry-run --ignore-scripts --offline --no-audit --no-fund |tail -2
for f in locale/fa/LC_MESSAGES/*.po; do msgfmt --check "$f" -o - | cmp - "${f%.po}.mo"; done
git diff --check
sed -n '/^($/,/^)$/p' docs/awim/phase-8a-acceptance.md | sed 's/pytest -v/pytest -qs/' | zsh -s
```

Project awim8owner569 uses compose.awim.yaml plus private local override, separate volumes and verified image IDs above (RepoDigests matched IDs). App local Torob, disabled payment and SMS. TLS health OK, fa RTL and en LTR on same route. Django client force_login redirected, actual password login succeeded with 200 discovery and operations. No production account. Two repeated read-only inspections agreed on all counts recorded above and audit hashes. The committed migration_fingerprint helper returned 39 groups SHA256 d3d95b845d51ad234592cdba89588c6a345882fd303cfec87025e9fc88f8bcc1 and 507 files SHA256 9624016b3bb118bc88121276a029aedecaa82b76a268278256a3f5d217e6464d. Neither reproduces the supplied historical aggregate. Historical equivalence NOT VERIFIED. Recover original projection generator and per-record manifests before closure. No data repair authorized.

```sh
shasum docs/awim/stage-d*.txt
uv run --locked manage.py shell -c '
from scripts.verification.fingerprint import migration_fingerprint
from django.db import connection,transaction
from apps.catalog.models import Product,Category
import hashlib,json
with transaction.atomic():
 c=connection.cursor()
 c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
 c.execute("select current_database(),system_identifier from pg_control_system()")
 print(c.fetchone())
 p=Product.objects.get(pk=303)
 print(p.status,p.selling_enabled,p.development_preview,Product.objects.filter(pk=305).exists(),Category.objects.filter(active=True,parent=None).count())
 c.execute("select status,selling_enabled,count(*) from catalog_product group by 1,2")
 print(c.fetchall())
 for t in "catalog_variant catalog_productimage orders_order orders_orderitem payments_paymentattempt orders_inventoryreservation orders_orderstatushistory".split():
  c.execute("select count(*) from "+t)
  print(t,c.fetchone())
f=migration_fingerprint(exclude_fields={"alt_en"},exclude_models={"catalog.DepartmentPresentation","catalog.CommercialChange","orders.OperationalEvent"})

print(f.get("media"),len(f["groups"]),hashlib.sha256(json.dumps(f["groups"],sort_keys=True).encode()).hexdigest())'
```

[Pillow advisory](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9) affects through 13.0.0, no patch listed. Potential process crash on specific signed integer ImageMath division or modulo. Production site-packages Python search only found PIL/ImageMath.py itself. Uploads use bounded JPEG/PNG/WebP verification, reject animation, transpose, convert and thumbnail. Catalog renditions, replacement and discovery do not use that arithmetic. No established reachable path. Residual indirect or future usage risk, monitor fixes and reassess on processing changes. No downgrade.

Trivy 0.77.0 default mirror.gcr.io HTTP 403, --db-repository ghcr.io/aquasecurity/trivy-db:2 TLS handshake timeout. Grype 0.124.0 alternative attempted. No trusted timestamp, package counts or severity verdict until successful database update. Retry Trivy procedure above or use

```sh
set -eo pipefail
docker run --rm -v awim8grypefinal:/.cache anchore/grype:latest db update
docker run --rm --network none -v awim8grypefinal:/.cache anchore/grype:latest db status
for img in postgres:17 nginx:stable awim-local:8a; do
  docker image save "$img" | docker run --rm -i --network none -v awim8grypefinal:/.cache -e GRYPE_DB_AUTO_UPDATE=false anchore/grype:latest docker-archive:/dev/stdin
done
```

### Superseding scan result

Grype retry after cache path error and interrupted download succeeded. Valid schema v6.1.11 built 2026-12-24T06:22:58Z. Offline version checks failed as expected, all three scans exited successfully with parseable JSON. [Reviewed package inventory](phase-8a-findings.md) added to manifest. Order critical/high/medium/low/negligible/unknown and matches with suggested fixes

- Application 2/66/78/13/54/0, 13 fixes
- PostgreSQL 9/145/162/43/118/4, 77 fixes
- Nginx 20/164/142/20/119/7, 21 fixes

No critical match supplied a fixed version. Perl Module::Load findings require relevant Perl loading operations. No such application path established. Check libxml2 parser use in DB and proxy, TIFF handling in proxy modules and curl features in proxy tooling against enabled modules and distribution backports. Installed packages alone do not prove exposure. Individual vendor applicability and remediation of high findings remain incomplete. Block deployment pending triage and tested same-line image updates. No blanket upgrades. Actual successful commands in private temporary directory

```sh
set -eo pipefail
d=/private/tmp/awim8final
docker run --rm -v awim8grype3:/.cache anchore/grype:latest db update
docker run --rm --network none -v awim8grype3:/.cache anchore/grype:latest db status
for img in postgres:17 nginx:stable awim-local:8a; do
docker image save "$img" > "$d/image.tar"
docker run --rm --network none -v awim8grype3:/.cache -v "$d/image.tar:/input.tar:ro" -e GRYPE_DB_AUTO_UPDATE=false anchore/grype:latest docker-archive:/input.tar -o json > "$d/${img%:*}.json"
done
```
