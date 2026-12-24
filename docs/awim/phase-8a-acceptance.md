# Phase 8A owner review

Owner acceptance pending. See phase-8-execution.md for exact commands, limitations and measurements. Acceptance covers local behavior only.

|Authorization sections|Disposition|Evidence or gate|
|---|---|---|
|1–5, 7–9|PASS — local engineering|Starting commit, accepted history, isolated resources and fingerprints in execution record|
|6, 10–12 technical research|PASS — local engineering|Official v3 and JWT documentation, gap review in torob-integration.md|
|10 seller eligibility, obligations, costs and account terms|REQUIRES AUTHORIZED ACCOUNT HOLDER|Unsent Persian inquiry in contract review|
|13–14|PASS — local engineering|Existing Django boundary, local and disabled modes, external startup rejection|
|15–20|PASS — isolated verification|tests/test_torob.py covers identity, lifecycle, eligibility, exclusions, stock events, prices, selectors and signed requests|
|21–22 local|PASS — local engineering|Parent canonical and variant selection, synthetic absolute URLs, existing SSR and indexing retained|
|23–24|PASS — isolated verification|Persian diagnostics, GET, permission and cache tests|
|25 dependency assessment|PASS — local engineering|Package scans and advisory disposition recorded separately from image findings|
|26|PASS — isolated verification|Invalid tokens, disabled mode, restricted staff, bounded inputs, explicit output fields and no public endpoint|
|27–28|PASS — isolated verification|Three catalog sizes, query plans, RSS and batch profile|
|29–32|PASS — isolated verification|Separate PostgreSQL and temporary media, full regression, deployment warning and preservation evidence|
|33–36 preparation|PASS — local engineering|Documentation, scoped local commits and checklist|
|36 owner execution|NOT VERIFIED|Await owner results|
|17, 20–22, 37 hosted acceptance|DEFERRED TO PHASE 8B WITH REASON|Requires verified origin, approved ingress, merchant participation, actual discovery, monitoring and synchronization|
|38|NOT VERIFIED|Phase 7 external gates remain outstanding as listed in phase-8.md|
|39–41|PASS — local engineering|Local report only, no commercial or infrastructure activation|

## Safe verification

From repository root in a fresh terminal with Docker running. The subshell uses a new disposable PostgreSQL container on a random loopback port. It stops only that container on exit. No existing environment needs to be started or edited.

```sh
(
set -eu
d=$(mktemp -d)
export POSTGRES_PASSWORD=$(openssl rand -hex 32)
export POSTGRES_USER=postgres POSTGRES_DB=awim8owner POSTGRES_HOST=127.0.0.1
cid=$(docker run --rm -d -e POSTGRES_PASSWORD -e POSTGRES_DB -p 127.0.0.1::5432 postgres:17)
trap 'docker stop "$cid" >/dev/null' EXIT
export POSTGRES_PORT=$(docker port "$cid" 5432/tcp | cut -d: -f2)
test -n "$POSTGRES_PORT"
until docker exec "$cid" pg_isready -U postgres -d awim8owner >/dev/null; do sleep 1; done
printf '%s\n' 'from config.settings.testing import *' 'from pathlib import Path' 'MEDIA_ROOT=Path(__file__).parent / "media"' > "$d/isolated_settings.py"
export PYTHONPATH="$d:$PWD" DJANGO_SETTINGS_MODULE=isolated_settings
uv run --locked pytest -v tests/test_torob.py --tb=short
)
```

Record pass, fail or unverified against each line. These are guided evidence checks, not a hosted trial.

1. Inspect the default disabled setting and rejected external mode in the execution record.
2. Check hidden, demonstration and selling-disabled exclusions in test_hidden.
3. Check invalid cover handling and variable identities in test_media and test_variable.
4. Review price, discount, stock and suspension in test_price_stock.
5. Check paid, expired and cancelled reservation cases in test_reserved.
6. Review publication, draft, archive and restoration in test_lifecycle.
7. Confirm Persian readiness output and no-store in test_diagnostics.
8. Confirm nonprivileged access rejection and POST rejection in the same test.
9. Check disabled behavior, invalid signatures and selectors in test_signed.
10. Review the existing storefront Chrome suite result and query count in test_cursor.
11. Compare isolation, fingerprints, security findings and benchmark limitations in the execution record.
12. Review remaining merchant and hosted gates. Do not send requests or activate services.

## Release restriction

Section 25 image CVE results — BLOCKED. Database download stalled. No current image clearance. See execution record for the retry. This does not authorize deployment.

## Owner session, 2026-12-24 UTC

In the repository root, define this helper in each new terminal. The existing private temporary files are required. Do not recreate the project if they are missing.

```sh
d=/private/tmp/awim8final
dc8() { docker compose --env-file "$d/env" -p awim8owner569 -f compose.awim.yaml -f "$d/local.yaml" "$@"; }
dc8 ps
curl --cacert "$d/tls/cert.pem" https://localhost:9543/health/ready/
dc8 exec app python manage.py changepassword 09000000008
```

The last command privately sets the temporary view-only staff password. Use the same synthetic mobile identifier at login. Certificate is self-signed, valid seven days from generation. Verify the SHA256 fingerprint against the browser using openssl x509 -in "$d/tls/cert.pem" -noout -fingerprint -sha256. Never bypass a mismatch or install global trust. Use only localhost. Stop with dc8 stop and restart with dc8 start. Never use down -v. When finished disable this isolated account with

```sh
dc8 exec app python manage.py shell -c 'from apps.accounts.models import User;print(User.objects.filter(mobile="09000000008",is_staff=True).update(is_active=False))'
```

Use https://localhost:9543 as the base below. The automated checks refer to the disposable test command above, separate from the owner site. PASS only if the stated result is observed. Record FAIL for a mismatch and NOT VERIFIED for an unperformed check.

|ID|Method and action|Expected result|
|---|---|---|
|01|Review config/settings/base.py and test_signed|Default disabled, disabled pull 404, external startup rejected. Owner app explicitly local.|
|02|Open /admin/catalog-discovery/ and review test_hidden|Three excluded synthetic drafts, one with demo flag. Test isolates selling and preview exclusions.|
|03|Inspect products 1 and 2 there, test_media and test_variable|Small image advice, distinct variant identities and invalid primary excluded.|
|04|Same page and test_price_stock|Base 18,000 Toman, discounts and stock changes reflected, suspension removes offers.|
|05|/admin/operations/ and test_reserved|Paid and pending synthetic fixtures, paid deduction and cancellation or expiry release tested separately.|
|06|Review test_lifecycle|Draft and archived omitted, restored draft remains omitted.|
|07|Inspect /admin/catalog-discovery/ on desktop and narrow screen|Readable RTL labels, checked time, identifiers and quantities.|
|08|Open /admin/ signed out then sign in. Review test_diagnostics|Login required, view-only access, permission denial 403 and mutation 405.|
|09|Review test_signed|Malformed, missing claims, wrong version, signature, audience and time failures rejected.|
|10|Open / and select English then Persian. Review test_complete_traversal|Same URL, English LTR and Persian RTL. No gaps or duplicates.|
|11|dc8 ps and execution record|Loopback 9180/9543 only, separate storage. Review timing and unresolved fingerprint and scan gates.|
|12|Read phase-8.md|Acknowledge external gates remain open without activating anything.|

No owner acceptance recorded.

Update 2026-12-24. Image scans completed via Grype. Security disposition remains open, see [findings](phase-8a-findings.md). Historical aggregate preservation remains unverified.
