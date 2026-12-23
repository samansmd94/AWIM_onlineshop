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
