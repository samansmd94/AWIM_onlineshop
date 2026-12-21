# AWIM Phase 5 — commercial integration readiness

## Phase 5.1 — accepted audit (2026-12-20)

Baseline: `ace3ffbe6be16ec70619b7d1af5f1b32fb3c157d`, branch `feature/v2-motion-marketplace`. Phase 4 owner accepted; 419 PostgreSQL + 81 browser + 5 JS = 505 complete-suite passes; production image and isolated runtime passed. Preserve single-vendor Iran storefront, FA/EN, Toman, approved motion and historical catalog. Phase 5.1 read-only investigation completed; Mac connection failed on final document write. Owner subsequently accepted the audit and authorized Phase 5.2 mocked SMS implementation only.

### Commercial architecture and gaps

| Area | Existing evidence | Outstanding |
|---|---|---|
| OTP | accounts/otp.py, views.py, mobile.py, session.py; test_customer_accounts.py | Production console-only gates; Kavenegar adapter; trusted network IP |
| Cart/checkout | cart/services.py, orders/services.py, tests/test_shopping.py and test_orders.py | Retain authoritative total, immutable snapshots, 20min reservation, locks/idempotency |
| Payments | payments/gateway.py, zarinpal.py, transport.py, services.py, views.py | Sandbox adapter exists; live mode and UI absent; provider compatibility/reconciliation |
| Fulfillment/reviews | payments/evidence.py, orders/services.py, reviews/services.py, reviews migration 0006 | Current verified evidence limited to mock/sandbox; live evidence policy and additive SQL migration needed |
| Shipping | shipping/models.py, services.py, admin.py | Business config only unless approved policy exceeds architecture |

OTP: canonical Iranian domestic ASCII numbers, +98/0098 and Persian/Arabic normalization, five-digit secrets.randbelow including leading zero, UUID-bound HMAC-SHA256, scope row locks on mobile/network, TTL 120s, cooldown 60s, 5 sends/mobile/hour, 20/network/hour, 5 failed attempts/challenge, 10 failures/mobile/hour. Challenge created before delivery; rate-counted failures closed and generic localized error; session-bound verify with constant-time compare, single consumption, inactive rejection, cart merge and safe_next. Account lookup occurs after valid OTP, administrator cookie/backend and permissions separate. Dev console logs code only in DEBUG, production disabled. SMS implementation needs explicit mode, TLS bounded transport, no retries, secret redaction, fail-closed configuration. Unix upstream REMOTE_ADDR may be empty; trusted proxy must supply single sanitized IP only over private socket, ignore arbitrary forwarded headers on direct TCP.

Payments: authoritative quote recalculated/digested under locks, token advisory lock, durable attempt, immutable amount/currency/provider/environment and terminal record guard (payments.0002), unique authority/reference and blocking attempt constraint. Provider verification outside transaction then row locks, matching amount, reservation/stock validity and atomic exactly-once finalization. Late success goes reconcile; expiry/cancel release stock, never silently mark paid. Mock verification and sandbox contract tests exist. No live transaction.
Confirmed gaps for 5.3: production provider/transport disabled; order history/detail and payment state presentation mock-only; strict status/authority/response envelope and separate A/S environment validation; callback today ignores OK/NOK, accepts duplicate/missing status and calls network even for terminal replay. 101 always unresolved: recover only via authoritative same-attempt amount/merchant/reference evidence, otherwise hold. Inquiry status never substitutes verification. Unknown/requesting with no authority needs audited operator workflow, no blind replay; handle uniqueness collisions and late refunds/reconciliation without rewriting immutable records. Production fulfillment and reviews currently reject live evidence, Python evidence and review SQL trigger must admit verified live only and preserve test isolation; narrow new migration later, no original DB modifications in this stage. Existing app/DB internal network and localhost TLS rehearsal prevent commercial egress/public callback until deployment configured.

### Official provider evidence verified 2026-12-20

Kavenegar [REST documentation](https://kavenegar.com/rest.html), [OTP service](https://kavenegar.com/sms/verification), [official Python example](https://github.com/kavenegar/kavenegar-examples-python/blob/master/verify_lookup.py). HTTPS GET example to api.kavenegar.com/v1/{API-KEY}/verify/lookup.json with receptor domestic number, token string, approved template, SMS default. Return envelope status 200 and entries with positive messageid, receiver, status, message; API acceptance is not final handset proof. Advanced service, approved template with token placeholder, permitted account/credit. Provider status table and delivery lookup (48h) documented; account debug mode suppresses actual sends, no separate sandbox endpoint established. Exact eligibility docs, IP restrictions, timeout/approval SLA and account-specific limits require provider confirmation. Avoid logging URL/key/token/response text; no live sends in audit.

Zarinpal [connection](https://www.zarinpal.com/docs/paymentGateway/connectToGateway), [sandbox](https://www.zarinpal.com/docs/paymentGateway/sandBox), [error codes](https://www.zarinpal.com/docs/paymentGateway/errorList), [currency](https://www.zarinpal.com/docs/paymentGateway/moreFeatures/currency), [inquiry](https://www.zarinpal.com/docs/paymentGateway/otherMethods/Inquiry), [gateway](https://www.zarinpal.com/payment-gateway). v4 JSON POST payment.zarinpal.com/pg/v4/payment/request.json, verify.json, inquiry.json; StartPay/{authority}. Merchant ID 36 chars, amount/description/callback, optional currency and metadata. Verify same immutable Rial amount/authority/merchant. 100 success and 101 prior verification, positive reference must be validated; missing/ambiguous reference unresolved. Query Authority and Status OK/NOK; no browser parameter proves paid. Sandbox same paths at sandbox.zarinpal.com with S-prefixed authority and arbitrary test UUID; docs not live evidence. -50 mismatch; registered domain/terminal/approval limits; -41 maximum 100 million Toman listed, production minimum and merchant-specific limits unverified (existing sandbox code 1000 Toman conservative local rule). Inquiry status cannot verify. No account eligibility or contractual guarantees inferred.

| Requirement | Existing | Official and gap | Plan 5.3 |
|---|---|---|---|
| v4 endpoints/redirect | fixed sandbox | production host and StartPay documented | separate allowlisted modes |
| Request/verify | JSON/UUID, IRT x10 | explicit IRR compatible, verify Rial | retain conversion, strict response/error validation |
| Authority | A/S regex | sandbox S only, production A example | mode-specific validation |
| Callback | authority scoped, generic page | OK/NOK contract | reject malformed/duplicate and never trust callback alone |
| Verify 100/101 | 100+positive ref, 101 unknown | replay 101 | bounded recovery with authoritative evidence |
| Inquiry/timeout | adapter/unknown states | inquiry informational | authorized reconciliation, no blind retries |
| Production | disabled, test-only evidence | merchant approved, registered domain | guarded prod settings, payment UI, live evidence SQL policy; separate approval |

Shipping: Province/City active flags, one-to-one ProvinceRate/CityRate enabled, fee integer Toman, free_threshold on net merchandise subtotal, estimate string. City overrides province; absent/disabled chosen rate rejected. Geography and rates editable in Persian admin. Snapshot+quote consistency prevents changing historical orders. Current original DB 2 provinces, 4 cities, 1 province rate, 2 city rates; all enabled, development only. No pickup/weight/carrier API. Recommend manually configured approved geography and fixed or province/city rates; if blocking entire province, deactivate province or disable all overrides. No rates invented.

### Prerequisites and plan

Before mocked work no provider credentials required. Before sandbox use isolated DB/fixtures and explicit network authorization, synthetic Zarinpal UUID. Before production: eligible authorized adult account holder, approved SMS advanced service/template/credit, verified merchant and registered HTTPS domain/callback, provider-approved identity/contract/settlement/tax requirements, trusted proxy and controlled egress, shipping and reconciliation policy, secure secret injection via ignored local .env/production environment (never chat or logs), separately authorized controlled verification. Exact provider eligibility/limits/approval turnaround and current min transaction amount must be confirmed. Legal/commercial policies, eligible products, inventory, licensed media, deployment and Torob later. Keep payment disabled, test evidence excluded, no automatic commercial activation.

Owner decisions: eligible authorized account holder/approval status; Persian-only vs English SMS (5.2 approved Persian single template); who handles reconciliation/refunds; origin/carrier/destinations/fees/threshold/estimates/remote/pickup; domain/hosting. No secret values requested.

| Stage | Objective / acceptance | Active effort estimate |
|---|---|---|
| 5.2 | Kavenegar mocked transport, OTP lifecycle, proxy, fail-closed settings | 0.75–1.5 days |
| 5.3 | Sandbox/live mode contract, payment UI, reconciliation, production evidence, targeted tests | 2–4 days |
| 5.4 | Owner-approved shipping admin configuration, verify supported/unsupported destinations | 0.5–1 day |
| 5.5 | Isolated bilingual end-to-end purchase and exception cases | 1–2 days |
| 5.6 | Acceptance, docs and separately authorized commit | 0.5–1 day |

Indicative 4.75–9.5 active working days, excluding provider/account approval, network access and policy uncertainties. Phase 6 manual commercial catalog, Phase 7 deployment, Phase 8 Torob and launch. Advanced automated sourcing/pricing/multi-vendor work deferred.

Audit tests: 31 passed in 0.23s (`tests/test_zarinpal.py tests/test_payment_transport.py tests/test_payment_defaults.py`). Existing test_customer_accounts/mobile/shopping cover sign-in, session/CSRF, rate limits, concurrency, failures and merge; orders/payments/reviews cover quote, shipping, locking, replay, timeout, rollback, late reconciliation, test isolation; browser tests cover bilingual checkout and OTP. Full Phase 4 suites not repeated. Add targeted provider contract/negative cases, production isolation, 101 evidence, reconciliation, and isolated integrated workflow in corresponding stages.

Preservation at Phase 5.1: original green_jewelry cluster 7714222304223326245, all 39 covered business-table fingerprints and 507-file media fingerprint match Phase 4 backup /Users/saman/awim-phase4-backup.hBiIMOIk/before.json excluding eleven optional English fields (present all blank). 8 departments, 0 subcategories, 39 published, 6 archived, 45 total, 0 selling-enabled, Gifts #305 archived, 17 orders, 18 items, 18 reservations, 16 payment attempts, 3 reviews, 3 revisions, 9 moderation records, 1 reply. No pending migrations. Docker socket unavailable for fresh mount inspection; prior verified Compose project greenjewelry-onlineshopproject and volume greenjewelry-onlineshopproject_postgres_data. No original data/media changes.

## Phase 5.2 — mocked Kavenegar integration and acceptance audit (2026-12-20)

Implemented the existing notification boundary in `apps/notifications/sms.py` using stdlib HTTPSConnection, fixed api.kavenegar.com, verified TLS, GET with encoded receptor/token/template and URL-encoded key, 64 KiB response bound, strict UTF-8/JSON (duplicate keys and nonfinite constants rejected), documented provider status and matching recipient/message ID. Accepted states 1/4/5/10; scheduled/unknown states fail closed, documented rejection states reject. Network interruption, timeout and uncertain HTTP/provider responses are ambiguous; no retries or redirects. Provider acceptance does not prove handset delivery. Timeout is per socket operation (default 5 seconds, permitted 1–10), not a total request deadline; DNS and multiple socket operations may exceed it. Errors contain only a generic message and internal category, without chained transport exceptions; Django sensitive-variable and POST filters protect error reports. No new interface strings or catalog changes.

| Setting | Default / activation rule |
|---|---|
| `SMS_MODE` | development `console`, production `disabled`; explicit `kavenegar` requires complete valid config |
| `KAVENEGAR_API_KEY` | empty; secret, private environment only |
| `KAVENEGAR_OTP_TEMPLATE` | empty; approved single template |
| `KAVENEGAR_NETWORK_ENABLED` | `0`; must explicitly be `1` for provider I/O, only in Kavenegar mode |
| `KAVENEGAR_TIMEOUT_SECONDS` | `5`; integer 1–10 |
| `OTP_CONSOLE_SMS` | derived from mode; contradictory legacy setting rejected; console also requires DEBUG |
| `OTP_DIGEST_SECRET` | existing dedicated production secret, unchanged |

Issuance commits a rate-counted challenge before external I/O, then rechecks under the mobile lock. Rejection, ambiguous transport failure, malformed response, expired or superseded challenge closes it and returns the existing localized generic failure. Cooldown and hourly quotas survive failures; no automatic duplicate sends. A persistence failure after acceptance leaves a rate-counted, unbound challenge to expire; no local session binding occurs. Successful acceptance binds the challenge to the requesting session; verification remains single-use and HMAC-SHA256 protected. Existing five-digit/120s/60s/5 mobile/20 network/5 challenge failures/10 mobile failures limits remain unchanged. Production opt-in `DJANGO_TRUST_UNIX_PROXY=1` is for the private Gunicorn Unix socket only; Nginx overwrites X-Forwarded-For with its connection peer and strips Forwarded. Django trusts the single IP only when REMOTE_ADDR is empty and opt-in is enabled; TCP peers ignore forwarded headers. IPv4-mapped IPv6 normalizes to IPv4; malformed addresses share an unknown key. The current Nginx rehearsal listens on IPv4; IPv6 ingress is not configured. Do not expose the Unix socket to untrusted processes or enable the opt-in on a different deployment boundary.

### Final regression evidence

- 163 focused PostgreSQL cases passed (63 new provider-specific cases), included in the complete run. Recovered `/tmp/awim-52-full.log`: **482 passed in 48.49s**; its final write follows the saved implementation and provider-test writes. Owner independently confirmed no remaining pytest process.
- Owner-local complete Chrome browser regression: **81 passed in 140.40s**. JavaScript: **5 passed**. Complete suites total **568 passes, zero reported failures**.
- Ruff lint and format (189 files), Django checks, migration consistency, dependency lock, Git whitespace and translation compiled byte checks passed during 5.2.1. 896 Django + 50 JS translated = 946 active translated messages; no untranslated or fuzzy entries. No dependencies or migrations added.
- Managed Docker socket denied; actual Nginx/Gunicorn runtime verification remains pending. Mocked proxy and provider tests passed. No provider networking, real SMS or commercial transactions.

### Final preservation audit

Original database green_jewelry/cluster 7714222304223326245. Owner independently verified original volume greenjewelry-onlineshopproject_postgres_data mounted at /var/lib/postgresql/data. Read-only 2026-12-20 audit: 37/39 table hashes and full media hash (507 files) match Phase 4 reference. All catalog, shipping, cart, order, inventory, payment and review hashes match; earlier catalog and historical counts preserved (39 published, 6 archived, 45 total, 8 root categories, zero selling-enabled/subcategories, archived #305, 17 orders, 18 items, 18 reservations, 16 payments, 3 reviews, 3 revisions, 9 moderation records, 1 reply). Eleven optional English fields remain blank and no pending migrations.

Exact OTP comparison: restricting current challenges to creation at or before the Phase 4 fingerprint file timestamp reproduces all 34 original rows and their exact hash. Two post-reference challenges exist, both closed, one consumed, neither with a failed attempt. User count remains four, no users joined or were newly mobile-verified after reference, one user has a post-reference login. Current aggregate staff 1, superusers 1, inactive 0; user-group/user-permission join hashes match. The user row hash differs; aggregate evidence supports authentication activity, but does not prove which historical user columns changed or that staff/superuser flags are unchanged. Historical user row inspection requires pg_restore (not installed locally; managed Docker denied). No restoration or user/OTP changes performed. No observed commercial integrity discrepancy. Do not infer the actor from timestamps.

### Exact proposed scope

Eight modified paths: `.env.example`, `apps/accounts/otp.py`, `apps/accounts/views.py`, `apps/notifications/sms.py`, `config/settings/base.py`, `config/settings/development.py`, `config/settings/production.py`, `config/settings/testing.py`. Three new paths: `config/settings/sms.py`, `docs/awim/phase-5.md`, `tests/test_kavenegar.py`. Eleven total, no deletions. Four historical audit outputs remain untracked and excluded. No staged files. Credential-signature review found only the existing placeholder in `.env.example`; synthetic test values are not credentials. Phase 5.2 is not accepted until outstanding runtime evidence and owner approval; Phase 5.3 has not begun. Commercial activation needs an eligible authorized account holder, approved activated service/template, privately supplied credentials, confirmed provider connectivity, separate network authorization and controlled live verification. Preserve disabled defaults.

### Isolated owner-local production proxy probe

From the repository root, run the entire block in Bash. Uses fresh images built from the current source, a private internal Docker network, a uniquely named socket volume, and no published ports or database. The temporary WSGI endpoint exercises the real Gunicorn configuration, real Nginx configuration and Django WSGIRequest plus the production OTP identity function, without enabling authentication or modifying application code. The additional loopback-only Gunicorn listener exists only in this probe to test the untrusted direct TCP path. Two simultaneous client containers provide distinct IPv4 sources. Actual Nginx IPv6 ingress is not configured; IPv6 normalization and direct IPv6 peer handling are asserted in mocked tests. The runtime probe below uses IPv4 only. All credentials and certificates are synthetic. The trap cleans up only resources created under the unique prefix, including the temporary directory; no existing development containers/volumes are touched. A successful run prints the final PASS line.

<!-- BEGIN PHASE52_PROXY -->
```bash
set -eu
scope="awim52-proxy-$(date +%s)-$$"
printf 'Verification scope: %s\n' "$scope"
work=$(mktemp -d "${TMPDIR:-/tmp}/awim52-proxy.XXXXXXXX")
cleanup() {
  docker rm -f "$scope-client-a" "$scope-client-b" "$scope-nginx" "$scope-app" >/dev/null 2>&1 || true
  docker volume rm "$scope-socket" >/dev/null 2>&1 || true
  docker network rm "$scope-net" >/dev/null 2>&1 || true
  rm -rf "$work"
}
trap cleanup EXIT
cat > "$work/probe.py" <<'PY'
import json
import django
from django.conf import settings
from django.core.handlers.wsgi import WSGIRequest
from django.db import connections

django.setup()
from apps.accounts.otp import request_network_key, network_key

def application(environ, start_response):
    assert settings.SMS_MODE == 'disabled'
    assert not settings.KAVENEGAR_NETWORK_ENABLED
    assert settings.PAYMENT_MODE == 'disabled' and not settings.ZARINPAL_NETWORK_ENABLED
    assert not settings.PUBLIC_INDEXING_ENABLED
    assert all(c.connection is None for c in connections.all())
    request = WSGIRequest(environ)
    remote = environ.get('REMOTE_ADDR')
    forwarded = environ.get('HTTP_X_FORWARDED_FOR', '')
    key = request_network_key(request)
    expected = forwarded if remote == '' else remote
    assert key == network_key(expected)
    body = json.dumps({'remote': remote, 'forwarded': forwarded,
                       'forwarded_header': environ.get('HTTP_FORWARDED', ''),
                       'key': key}).encode()
    start_response('200 OK', [('Content-Type', 'application/json'),
                              ('Content-Length', str(len(body)))])
    return [body]
PY
cat > "$work/client.py" <<'PY'
import http.client, json, ssl, sys
mode = sys.argv[1]
spoof = '203.0.113.99'
headers = {'Host': 'localhost', 'X-Forwarded-For': spoof,
           'Forwarded': 'for=203.0.113.99', 'Connection': 'close'}
if mode == 'proxy':
    con = http.client.HTTPSConnection('proxy', 8443, timeout=5,
        context=ssl.create_default_context(cafile='/probe-cert.pem'))
else:
    con = http.client.HTTPConnection('127.0.0.1' if mode == 'direct' else '::1', 18080, timeout=5)
con.connect()
source = con.sock.getsockname()[0]
con.request('GET', '/', headers=headers)
response = con.getresponse()
assert response.status == 200, response.status
result = json.loads(response.read())
con.close()
if mode == 'proxy':
    assert result['remote'] == '', result
    assert result['forwarded'] == source and result['forwarded'] != spoof, result
    assert result['forwarded_header'] == '', result
else:
    assert result['remote'] == source and result['forwarded'] == spoof, result
print(result['key'])
PY
cat > "$work/cert.cnf" <<'CONF'
[req]
distinguished_name=dn
x509_extensions=ext
prompt=no
[dn]
CN=proxy
[ext]
subjectAltName=DNS:proxy
basicConstraints=critical,CA:TRUE
CONF
openssl req -x509 -newkey rsa:2048 -nodes -days 1 -config "$work/cert.cnf" -keyout "$work/key.pem" -out "$work/cert.pem" 2>/dev/null
chmod 644 "$work/probe.py" "$work/client.py" "$work/cert.pem"
docker build -t "$scope-app" -f deploy/Dockerfile .
docker build -t "$scope-nginx" -f deploy/Dockerfile.nginx .
docker network create --internal "$scope-net" >/dev/null
docker volume create "$scope-socket" >/dev/null
docker run -d --name "$scope-app" --network none \
  -e DJANGO_SECRET_KEY=synthetic-proxy-probe-only \
  -e OTP_DIGEST_SECRET=synthetic-proxy-probe-digest-secret-0000 \
  -e DJANGO_ALLOWED_HOSTS=localhost -e POSTGRES_PASSWORD=synthetic-unused \
  -e POSTGRES_DB=unused -e POSTGRES_HOST=127.0.0.1 \
  -e DJANGO_TRUST_UNIX_PROXY=1 -e DJANGO_HSTS_SECONDS=0 \
  -e SMS_MODE=disabled -e KAVENEGAR_NETWORK_ENABLED=0 \
  -e PAYMENT_MODE=disabled -e ZARINPAL_NETWORK_ENABLED=0 -e PUBLIC_INDEXING_ENABLED=0 \
  -v "$scope-socket:/run/gj" \
  --mount "type=bind,src=$work/probe.py,dst=/tmp/probe.py,readonly" \
  --mount "type=bind,src=$work/client.py,dst=/tmp/client.py,readonly" \
  "$scope-app" gunicorn -c deploy/gunicorn.conf.py --pythonpath /tmp \
  --bind unix:/run/gj/gunicorn.sock --bind 127.0.0.1:18080 probe:application >/dev/null
for i in $(seq 1 30); do
  if docker exec "$scope-app" test -S /run/gj/gunicorn.sock; then break; fi
  sleep 1
done
docker exec "$scope-app" test -S /run/gj/gunicorn.sock
docker run -d --name "$scope-nginx" --network "$scope-net" --network-alias proxy \
  --group-add 10001 -v "$scope-socket:/run/gj:ro" \
  --mount "type=bind,src=$PWD/deploy/nginx.conf,dst=/etc/nginx/nginx.conf,readonly" \
  --mount "type=bind,src=$work/cert.pem,dst=/certs/cert.pem,readonly" \
  --mount "type=bind,src=$work/key.pem,dst=/certs/key.pem,readonly" \
  --entrypoint nginx "$scope-nginx" -g 'daemon off;' >/dev/null
for suffix in a b; do
  docker run -d --name "$scope-client-$suffix" --network "$scope-net" \
    --mount "type=bind,src=$work/cert.pem,dst=/probe-cert.pem,readonly" \
    --mount "type=bind,src=$work/client.py,dst=/tmp/client.py,readonly" \
    --entrypoint python "$scope-app" -c 'import time; time.sleep(600)' >/dev/null
done
for i in $(seq 1 30); do
  if a=$(docker exec "$scope-client-a" python /tmp/client.py proxy 2>/dev/null); then break; fi
  sleep 1
done
a=$(docker exec "$scope-client-a" python /tmp/client.py proxy)
a_again=$(docker exec "$scope-client-a" python /tmp/client.py proxy)
b=$(docker exec "$scope-client-b" python /tmp/client.py proxy)
direct=$(docker exec "$scope-app" python /tmp/client.py direct)
test "$a" = "$a_again"
test "$a" != "$b"
test "$a" != "$direct"
test "$b" != "$direct"
printf '%s\n' 'PASS: isolated production proxy, distinct stable network identities, spoofed headers rejected, direct TCP ignored, no database or provider connections.'
```
<!-- END PHASE52_PROXY -->

The IPv4 probe deliberately uses a spoofed IP and Forwarded header on every request. Expected: same client key repeats, the other client key differs, and the direct loopback key differs. The diagnostic handler checks the real WSGI metadata and never connects to a database. IPv6 proxy ingress is not exposed by the current Nginx configuration; do not claim live IPv6 ingress verification. Images remain locally tagged with the unique printed scope if further inspection is needed; remove those exact two tags with `docker image rm` if desired.

### Optional exact historical user-column comparison (owner-local)

The archive contains the historical rows, but managed Docker cannot run its pg_restore executable. This command streams only the user-table COPY text from the verified archive into Python memory without connecting pg_restore to a database. The current rows are read in a read-only PostgreSQL transaction. It validates the decoded archive against the prior fingerprint before reporting changed field names and counts. No sensitive row values are printed. If parsing fails, the comparison must be considered unverified. Run from the repository root with the usual development environment.

<!-- BEGIN PHASE52_USER_AUDIT -->
```bash
uv run --locked python manage.py shell --settings=config.settings.development <<'PY'
import collections, hashlib, json, pathlib, re, subprocess
from django.core.serializers.json import DjangoJSONEncoder
from django.db import connection, transaction
from apps.accounts.models import User

backup = pathlib.Path('/Users/saman/awim-phase4-backup.hBiIMOIk')
reference_text = (backup / 'before.json').read_text()
reference = json.loads(reference_text[reference_text.index('{'):])
with (backup / 'development.dump').open('rb') as archive:
    result = subprocess.run(['docker', 'exec', '-i', 'greenjewelry-onlineshopproject-db-1',
        'pg_restore', '--data-only', '--table=accounts_user', '--file=-'],
        stdin=archive, stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
assert result.returncode == 0, 'Archive extraction failed'
lines = result.stdout.decode('utf-8').splitlines()
header = re.compile(r'^COPY (?:public\.)?accounts_user \(([^)]+)\) FROM stdin;$')
start, match = next((i, m) for i, line in enumerate(lines) if (m := header.fullmatch(line)))
columns = [c.strip().strip('"') for c in match.group(1).split(',')]
fields = {f.column: f for f in User._meta.concrete_fields}
assert set(columns) == set(fields), 'Historical and current user schemas differ'
end = lines.index(r'\.', start + 1)
escape = re.compile(r'\\([0-7]{1,3}|x[0-9a-fA-F]{1,2}|.)')
replacements = {'b':'\b','f':'\f','n':'\n','r':'\r','t':'\t','v':'\v','\\':'\\'}
def unescape(value):
    if value == r'\N':
        return None
    def decode(m):
        chunk = m.group(1)
        if chunk in replacements: return replacements[chunk]
        if chunk.startswith('x') and len(chunk) > 1: return chr(int(chunk[1:], 16))
        if chunk.isdigit(): return chr(int(chunk, 8))
        return chunk
    return escape.sub(decode, value)
historical = []
for line in lines[start+1:end]:
    parts = line.split('\t')
    assert len(parts) == len(columns), 'Unexpected COPY row'
    row = {}
    for column, value in zip(columns, parts):
        field = fields[column]
        decoded = unescape(value)
        row[field.attname] = None if decoded is None else field.to_python(decoded)
    historical.append(row)
historical.sort(key=lambda row: row[User._meta.pk.attname])
digest = hashlib.sha256(json.dumps(historical, cls=DjangoJSONEncoder, sort_keys=True, ensure_ascii=False).encode()).hexdigest()
assert digest == reference['groups']['accounts.User']['sha256'], 'Historical row fingerprint mismatch; no conclusions'
with transaction.atomic():
    with connection.cursor() as cursor:
        cursor.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
    current = list(User.objects.order_by('pk').values())
pk = User._meta.pk.attname
old = {row[pk]: row for row in historical}
new = {row[pk]: row for row in current}
changes = collections.Counter(field for identity in old.keys() & new.keys() for field in old[identity] if old[identity][field] != new[identity][field])
print('Historical user fingerprint verified; added:', len(new.keys()-old.keys()), 'removed:', len(old.keys()-new.keys()))
print('Changed fields and number of affected rows:', dict(sorted(changes.items())))
print('Privilege fields changed:', any(field in changes for field in ('is_staff','is_superuser','is_active')))
PY
```
<!-- END PHASE52_USER_AUDIT -->

## Phase 5.2 final technical acceptance (2026-12-20)

Owner-local historical archive comparison validated the original user fingerprint before comparing rows. No users added or removed; exactly one `last_login` changed, no privilege fields changed. All 34 original OTP challenges unchanged; two subsequent challenges explain the difference. Permission membership, all commercial/financial hashes and complete 507-file media hash match. No authentication record changes performed to force equality.

Owner-local runtime scope `awim52-proxy-1797773509-11192`: application build 34/34, manifest `sha256:a5951717f44b77e2a47cc40cf3971944061c158eaa6c041099612c0cdf2c715b`; Nginx build 6/6, manifest `sha256:c1fa31b1d3bb3668bdb0cf8e5409ca0055995d2b70f8566de5685a970c80ae82`. PASS: isolated production proxy, distinct stable network identities, spoofed headers rejected, direct TCP ignored, no database or provider connections. This establishes isolated IPv4 proxy/direct TCP behavior, with IPv6 runtime, rate-limit exhaustion, actual handset delivery and deployed service verification outside this probe. 482 PostgreSQL (48.49s), 81 browser (140.40s), 5 JS = 568 complete suite passes; 946 translations, no fuzzy/untranslated. Phase 5.2 technically accepted; commercial activation pending.

## Phase 5.3 — authorized mocked payment implementation (2026-12-20)

Official Zarinpal documentation rechecked 2026-12-20: [request/verify](https://www.zarinpal.com/docs/paymentGateway/connectToGateway), [sandbox](https://www.zarinpal.com/docs/paymentGateway/sandBox), [errors](https://www.zarinpal.com/docs/paymentGateway/errorList), [inquiry](https://www.zarinpal.com/docs/paymentGateway/otherMethods/Inquiry), [currency](https://www.zarinpal.com/docs/paymentGateway/moreFeatures/currency). API v4 JSON POST, 36-character merchant ID, explicit IRR request amount, verify same amount and authority; sandbox S prefix and UUID; production A examples. Inquiry expressly informational; cannot verify from inquiry alone. Production account-specific limits and exact live compatibility remain unverified. No external API transaction permitted. Existing payment evidence and financial constraints must remain intact.

### Phase 5.3 implementation progress

The existing gateway/service/immutable attempt architecture now has an isolated production adapter with fixed production host and A-prefixed authority; sandbox requires S prefix. Production configuration rejects mock/sandbox and contradictory network selection, defaults disabled, requires canonical UUID and HTTPS callback at the declared callback path; provider request uses explicit IRR and a single integer Toman-to-Rial conversion. Official maximum is 100,000,000 Toman; provider/account-specific minimum remains unverified (positive internal amount, existing sandbox test minimum preserved). Transport uses verified TLS, allowlisted host/path, POST, 64 KiB response bound, strict UTF-8/JSON, 10s socket operation timeout, no redirects or retries; DNS/multiple operations can exceed timeout. Sanitized failures carry no original exception context. Provider request errors with documented explicit validation/terminal rejection and no authority close as failed; other responses remain unresolved, blocking another attempt. The merchant identifier is bound to the attempt by SHA-256 fingerprint, not plaintext. Existing historical sandbox attempts without a merchant binding cannot be reverified or redirected with newly configured credentials.

Callback requires one Authority and one Status (OK/NOK), correct environment and merchant binding. NOK does not authorize payment or establish definitive failure; keep the obligation for reconciliation. OK triggers authoritative verification of the original amount, and terminal replays do not repeat provider calls. No session is needed for callback; generic response contains no order data. Customer payment initiation retains ownership and CSRF. Successful verification stores only positive reference, code and timestamp; card fields/raw payload discarded. Provider calls outside row locks; finalization retains order/inventory locks and reservation validity. A conflicting reference rolls back inventory, leaves unknown and blocks new request. Verified funds that cannot fulfill remain reconcile with evidence, without reopening cancelled orders or reducing stock.

| Code 101 case | Behavior |
|---|---|
| Locally terminal verified/reconcile | Return immutable evidence, no API replay |
| Positive reference and explicit matching original Rial amount and authority (merchant bound to request) | Recover through same stock/reservation checks |
| Missing reference/amount/authority or conflict | Unknown, no new attempt |
| Late authoritative success | Reconcile, preserve reference, no stock deduction |
| Inquiry | Informational only; never finalizes |

Operational command `reconcile_payment <attempt-uuid>` displays sanitized state without network. Explicit `--verify` invokes normal authoritative verification for unresolved Zarinpal attempts with authority and matching configuration only; terminal rows never mutate. Operator must be authorized for financial reconciliation and use server command access. No authority/unknown request: investigate provider dashboard/support using authorized procedure; do not generate a second obligation. No manual mark-paid or refund action. Provider-specific 101 complete evidence availability remains a commercial compatibility uncertainty.

Two pending additive migrations: `payments.0004_paymentattempt_merchant_fingerprint` adds blank default non-editable field, needed to prevent merchant reconfiguration from reinterpreting a durable attempt; historical records remain blank and immutable. `reviews.0009_commercial_payment_evidence` replaces only eligibility function, preserving historical trigger behavior and allowing verified production Zarinpal evidence with amount, reference, authority, merchant binding, response code and consumed reservations; test evidence still gated in production. Reverse restores existing function before dropping new field; rollback of merchant field would discard newly created binding, so after commercial activity do not roll back without separate financial review. Original database migrations remain unapplied; isolated PostgreSQL verified initial and reverse/upgrade migration chain. Original application requires authorized migration rollout before using updated payment queries.

Focused verification: 129 passed in 10.79s before final refinements; 24 provider-focused tests passed in 2.04s after adding additional production coverage. JS 5 passed; Ruff, Django checks, migration consistency, translation compilation and 897 Django + 50 JS translated (947 total) passed. Full final suites pending. No real service activation.

### Final Phase 5.3 technical verification checkpoint

Complete non-browser PostgreSQL suite: **508 passed in 49.84s**, 26 new provider-specific cases (included in total). Initial complete run had one migration-catalog assertion failure because reversing the older orders migration correctly also reverses its dependent review-function replacement. Updated the assertion to compare the exact restored Phase 3 function SQL and exact re-applied catalog; focused reversal passed. The historical upgrade test now projects out the newly added merchant field while comparing all earlier columns. Previous meaningful assertions remain intact. Production-focused tests 26/26, including concurrent verification outside transaction, duplicate reference rollback, 101 late recovery, explicit rejection, callback validation, merchant mismatch, authoritative reconciliation, commercial fulfillment/review eligibility and transport redaction. JS 5/5; Ruff lint/format (194 files), Django checks, migration consistency, dependency lock, Git whitespace and both compiled translations verified; 947 translated, zero untranslated/fuzzy. No new dependencies.

Fresh original Phase 5.3 starting fingerprint `/tmp/awim-53-before.json` captured before implementation. Final read-only comparison excludes the previously excluded English fields and the still-unapplied new merchant column; **39/39 business tables and complete media fingerprint (507 files) exactly match**; database green_jewelry, cluster 7714222304223326245. Original database remains untouched; migration plan exactly payments.0004 and reviews.0009. SQL review: merchant column varchar(64) NOT NULL, existing rows initialized blank, no data rewrite of financial records; review function replaced by reviewed SQL. Before any separately authorized original migration, use the existing private verified database/media backup and fingerprint procedure, extending the historical comparison projection to exclude `merchant_fingerprint` from the post-migration shared-schema comparison. Verify blank historical merchant values, no pending migrations, exact projected fingerprints and archived Gifts #305. No migration executed against original.

Working-tree scope at checkpoint: 25 modified paths and 10 new paths, 35 files total, zero deletions; four historical audit outputs excluded. Includes the 11 previously accepted Phase 5.2 paths. Phase 5.3 changes: apps/orders/views.py; apps/payments/evidence.py, gateway.py, models.py, services.py, transport.py, views.py, zarinpal.py; apps/payments/management/__init__.py, commands/__init__.py, commands/reconcile_payment.py; apps/payments/migrations/0004_paymentattempt_merchant_fingerprint.py; apps/reviews/migrations/0009_commercial_payment_evidence.py; config/settings/payment.py, production.py; .env.example; locale/fa/LC_MESSAGES/django.po and django.mo; templates/orders/detail.html and templates/payments/callback.html; tests/test_orders.py, test_payment_defaults.py, test_payments.py, test_reviews.py, test_stage3.py, test_zarinpal_production.py; this document. No shipping, catalog data, OTP-security or storefront-design changes. Sanitized credential signature scan no matches; Git index empty.

Commercial activation remains separately gated: eligible authorized merchant account holder, completed provider verification and approved domain, private merchant configuration, public HTTPS callback, provider connectivity and live compatibility, explicit authorized network activation, controlled transaction verification and authorized reconciliation responsibility. No commercial accounts or transactions created. No deployment, stage or commit; Phase 5.4 not started.

Managed full Chrome regression attempted after the 508-pass run; failed on browser startup before any application assertion, `TargetClosedError`, Chrome `SIGABRT`, `kill EPERM` (2.42s). Do not count as a browser pass. Owner-local verification: `uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short`. Managed Docker socket still permission denied; no fresh production image runtime check performed in scope. Phase 5.3 implementation and PostgreSQL/JS verification complete, browser verification and separately authorized original migration rollout pending. No commercial activation authorized.

## Phase 5.3.1 — financial migration safety and acceptance audit (2026-12-20)

### Verification and original state

Owner-local complete Chrome regression: **81 passed in 139.76s**. Together with 508 PostgreSQL (49.84s) and 5 JavaScript passes, **594 complete-suite executions, zero failures**. Earlier quality/translation/lock checks unchanged (194 formatted files, 947 translated, zero untranslated/fuzzy). One additional narrowly scoped migration compatibility test passed in 1.98s, separately reported and not added to the earlier complete-suite total. No full suite repeated. Repository root, branch `feature/v2-motion-marketplace`, HEAD `ace3ffbe6be16ec70619b7d1af5f1b32fb3c157d`, 25 modified + 10 new = 35 intended files, no deletions or staged entries. Four historical audit files preserved and excluded. Only documentation and the already-modified review test changed during 5.3.1.

Read-only original DB audit: green_jewelry/cluster 7714222304223326245, 39/39 shared-schema table hashes and full media hash exactly match the fresh Phase 5.3 reference. All expected counts confirmed: 8 categories, 0 children, 45 products (39 published, 6 archived, 0 selling-enabled), #305 archived, 17 orders, 18 items, 18 reservations, 16 payment attempts, 3 reviews, 3 revisions, 9 moderation records, 1 reply, 36 OTP challenges, 4 users, 507 media files, 0 missing referenced product media. All 3 reviews published, attached to live product identities and currently eligible via existing test-payment policy. Production will exclude their historical test-only purchase evidence from public verified-purchase results, even though their stored approval/history remains. No original data or media writes. Managed Docker socket denied; original volume previously owner-verified; reconfirm at rollout.

| Provider | Environment | State | Count | New fingerprint after migration |
|---|---|---|---:|---|
| mock | test | cancelled | 2 | empty |
| mock | test | failed | 4 | empty |
| mock | test | ready | 2 | empty |
| mock | test | unknown | 1 | empty |
| mock | test | verified | 7 | empty |

No existing sandbox or production attempts. The original schema has no merchant column. Mock attempts retain their test-only interpretation and original state; ready/unknown rows continue to block duplicate requests, and production does not reinterpret them. Historical terminal results remain immutable; hypothetical old sandbox attempts have blank binding, so unresolved verification/redirect fails closed under any new merchant config. Terminal attempts can be returned as stored history without provider I/O. No authoritative commercial evidence is manufactured. The adapter requires an already canonical lowercase hyphenated UUID (`str(uuid.UUID(value)) == value`); hashes its UTF-8 bytes with SHA-256. Provider/environment are separately stored immutable fields and checked against configured provider before using the hash. Hash is not encrypted, cannot directly recover the UUID, but a guessed merchant UUID can be checked against it; never expose or treat hash as authorization. No raw merchant key is stored in this field, and no existing values are backfilled with a real merchant binding.

### Exact migration inventory and safety

**payments.0004_paymentattempt_merchant_fingerprint** depends on `payments.0003_alter_paymentattempt_options_and_more`. Django `AddField` CharField(max_length=64, blank=True, default='', editable=False). Generated PostgreSQL:

```sql
BEGIN;
ALTER TABLE "payments_paymentattempt" ADD COLUMN "merchant_fingerprint" varchar(64) DEFAULT '' NOT NULL;
ALTER TABLE "payments_paymentattempt" ALTER COLUMN "merchant_fingerprint" DROP DEFAULT;
COMMIT;
```

This is a physical schema change; the constant empty default initializes all 16 historical rows logically (PostgreSQL 17 supports fast constant-default column addition), then the DB default is removed. No historical financial field is assigned or rewritten by a RunPython/UPDATE operation. NOT NULL is new for this column, no uniqueness/index/other constraint changes. The existing JSONB comparison in `gj_payment_guard` excludes only state/authority/reference/verified_at/response_code/failure; the new column is consequently immutable even while unresolved. Existing authority immutable once assigned and all terminal rows (`verified`, `reconcile`, `failed`, `cancelled`) immutable, deletion blocked, mock receipts immutable. The existing positive amount, unique provider/environment/authority and reference, unique identifier, primary/FK, and partial unique blocking index remain intact. AccessExclusive table lock is held through the migration transaction; with writers stopped and no long reader, estimated subsecond to a few seconds on 16 rows, lock waits can dominate. Reverse drops the column and permanently discards merchant bindings established after rollout; reverse only before commercial activity with separate approval and verified backup.

**reviews.0009_commercial_payment_evidence** depends on `reviews.0008_alter_review_options_and_more` AND `payments.0004_paymentattempt_merchant_fingerprint`. Django `RunSQL(SQL, REVERSE)` runs `BEGIN; CREATE OR REPLACE FUNCTION gj_invalidate_review_eligibility() RETURNS trigger LANGUAGE plpgsql AS $$ ... END $$; COMMIT;` (complete generated SQL: `uv run --locked python manage.py sqlmigrate reviews 0009 --settings=config.settings.development`). No table/column/constraint modification, no immediate UPDATE/INSERT/DELETE of review data, no recreated triggers. Function replacement changes future evaluation: same order/customer/product snapshot correspondence, paid order in allowed fulfillment states, all items have consumed reservations, matching payment amount and IRT, verified state and timestamp. Production branch additionally requires Zarinpal production, 100/101 reference, 64 lower-hex binding, A-prefixed authority and positive numeric reference; test branch only when PostgreSQL setting `green_jewelry.allow_test_review_payments=on`. Ordering also filters verified timestamp and identical eligible provider policy. ORM `verified_attempts` uses those payment predicates with `PAYMENT_ALLOW_MOCK` instead of DB GUC; qualifying_items requires paid order, matching snapshot product and all reservations consumed. Development/testing pair true/on; production false/off. Current original DB setting on verified. A PostgreSQL role with direct SQL writes or ability to change custom session GUC is a trusted operational boundary; SQL field checks are not independent provider authentication and do not prevent a privileged writer from fabricating a newly inserted row. Real verification must enter the trusted service using bound merchant, original authority/amount and authorized provider response. Code 101 additionally requires explicit amount and authority matching the same immutable attempt and a positive reference; merchant binding checked before I/O, echoed merchant if present must match. Incomplete/conflicting responses remain unknown; inquiry alone not evidence. Existing reference uniqueness and atomic finalization prevent duplicate inventory deduction. Terminal success replay returns immutable state. Confirmed no current production evidence manufactured.

Current attached enabled triggers read from pg_trigger: `gj_review_order_invalidation` AFTER UPDATE OF payment, fulfillment on orders_order WHEN changed; `gj_review_reservation_invalidation` AFTER UPDATE OF state on orders_inventoryreservation WHEN changed. Both execute same function; existing `gj_payment_guard` and `gj_receipt_guard` BEFORE UPDATE/DELETE remain unchanged. ALTER FUNCTION catalog operations lock function/catalog metadata transactionally; no review scan at migration time; subsequent triggering order/reservation changes lock candidate review rows and may unpublish, supersede revision, record invalidate or alternate evidence. Runtime SQL and application policies match for canonical stored numeric product snapshots. Three existing development reviews retain eligibility; production evidence policy intentionally excludes test-only purchases. Reversal replaces exact prior 0006 function, removes production eligibility for future evaluations, does not retroactively restore reviews/future moderation history. Reverse dependency ordering must replace function before dropping merchant column. Each migration Django atomic by default on PostgreSQL; both in order, not a single combined transaction. A failure in second can leave first applied, keep writers stopped and inspect plan; do not blindly reverse. Seconds expected for tiny DB, no guarantee; lock contention can delay.

### Isolated evidence and runtime

Earlier full tests covered guard reversal/reapplication, exact restored function definition, historical record/media comparison, production review/fulfillment evidence, duplicate references and concurrent verification, code 101 explicit evidence, sandbox/mock isolation and production configuration. Confirmed focused gap: direct Phase 5.2 leaf-to-leaf historical upgrade and explicit blank binding assertion. Added one isolated test into existing test_reviews.py: representative verified mock, verified sandbox and unresolved sandbox plus published review/media. Projects only new merchant column, checks exact old and new fingerprints, empty binding for all three attempts, merchant update guard even on unresolved, terminal historical interpretation, development eligibility and production exclusion. **1 passed in 1.98s**. No application changes, no original DB migration experiment.

Managed local production settings probe passed twice (default and synthetic configured production with networking disabled). Asserted no configured provider, SMS disabled, PAYMENT_ALLOW_MOCK false, both network flags false, PostgreSQL GUC option off, existing private socket proxy settings, no DB connection. New production image runtime is outstanding due managed Docker permission denied. Rebuild only isolated verification image from current source, not a deployment; owner-local procedure below. Prior Phase 5.2 actual IPv4 Nginx/Gunicorn probe still covers unchanged boundary; this new probe checks final image settings and packaging, not full production deployment or real provider behavior.

### Owner-local controlled backup and migration rollout (prepared only)

Before running either block, stop runserver (Ctrl-C in its terminal), workers, scheduled jobs and all writers including admin sessions. Keep original PostgreSQL running. Check `lsof -nP -iTCP:8000 -sTCP:LISTEN` and `pgrep -fl 'manage.py runserver|gunicorn|celery'`; stop any application writers manually. The following blocks are complete Bash procedures. Run from repository root only after reviewing them. The first is backup-only; the second requires separate explicit migration authorization. Use a fresh private directory and never reuse a prior backup. No credentials printed. Archive readability does not constitute a restoration rehearsal.

<!-- BEGIN PHASE531_BACKUP -->
```bash
set -euo pipefail
umask 077
test "$(git rev-parse --show-toplevel)" = '/Users/saman/Desktop/Tech/Programming/Ai Coding/ProMax AI/AWIM_onlineshop'
test "$(git branch --show-current)" = feature/v2-motion-marketplace
test "$(git rev-parse HEAD)" = ace3ffbe6be16ec70619b7d1af5f1b32fb3c157d
test -z "$(git diff --cached --name-only)"
project=greenjewelry-onlineshopproject
container=$(docker compose -p "$project" ps -q db)
test -n "$container"
test "$(docker inspect -f '{{.Name}}' "$container")" = /greenjewelry-onlineshopproject-db-1
test "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/var/lib/postgresql/data"}}{{.Name}}{{end}}{{end}}' "$container")" = greenjewelry-onlineshopproject_postgres_data
test "$(docker compose -p "$project" exec -T db sh -ec 'psql -XAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "select current_database(), system_identifier from pg_control_system()"')" = 'green_jewelry|7714222304223326245'
export AWIM_BACKUP_DIR=$(mktemp -d "$HOME/awim-phase531-backup.XXXXXXXX")
uv run --locked python manage.py shell --settings=config.settings.development <<'PY'
import json, os
from pathlib import Path
from django.conf import settings
from django.db import connection
from django.db.migrations.executor import MigrationExecutor
from scripts.verification.fingerprint import migration_fingerprint
with connection.cursor() as c:
    c.execute('select current_database(), system_identifier from pg_control_system()')
    assert c.fetchone() == ('green_jewelry', 7714222304223326245)
    c.execute("select count(*) from pg_stat_activity where datname=current_database() and pid<>pg_backend_pid() and backend_type='client backend'")
    assert c.fetchone()[0] == 0, 'Other DB client connections remain; stop writers and close clients'
assert Path(settings.MEDIA_ROOT).resolve() == Path('media').resolve()
e = MigrationExecutor(connection)
p = [(m.app_label,m.name,back) for m,back in e.migration_plan(e.loader.graph.leaf_nodes())]
assert p == [('payments','0004_paymentattempt_merchant_fingerprint',False),('reviews','0009_commercial_payment_evidence',False)], p
report = migration_fingerprint(exclude_fields={'merchant_fingerprint'})
assert len(report['groups']) == 39 and report['media']['files'] == 507 and report['missing_product_media'] == 0
Path(os.environ['AWIM_BACKUP_DIR'],'before.json').write_text(json.dumps(report,sort_keys=True))
print('PASS: identity, exact migration plan, historical fingerprint')
PY
uv run --locked python manage.py migrate --plan --settings=config.settings.development
uv run --locked python manage.py sqlmigrate payments 0004 --settings=config.settings.development > "$AWIM_BACKUP_DIR/payments-0004.sql"
uv run --locked python manage.py sqlmigrate reviews 0009 --settings=config.settings.development > "$AWIM_BACKUP_DIR/reviews-0009.sql"
docker compose -p "$project" exec -T db sh -ec 'test "$POSTGRES_DB" = green_jewelry && pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$AWIM_BACKUP_DIR/development.dump"
tar -czf "$AWIM_BACKUP_DIR/media.tar.gz" media
docker compose -p "$project" exec -T db pg_restore --file=/dev/null < "$AWIM_BACKUP_DIR/development.dump"
tar -tzf "$AWIM_BACKUP_DIR/media.tar.gz" > /dev/null
(cd "$AWIM_BACKUP_DIR" && shasum -a 256 development.dump media.tar.gz before.json payments-0004.sql reviews-0009.sql > SHA256SUMS && shasum -a 256 -c SHA256SUMS)
ls -lh "$AWIM_BACKUP_DIR"
printf 'Verified backup: %s\n' "$AWIM_BACKUP_DIR"
```
<!-- END PHASE531_BACKUP -->

After backup verification and separate explicit authorization only, export `AWIM_BACKUP_DIR` to the exact newly printed directory. Keep writers stopped. The apply block rechecks the backup and SQL, DB identity, exact plan, and unchanged full historical fingerprint (only new field excluded; includes all eleven English fields). Session lock_timeout 5s and statement_timeout 60s bound DDL execution on this connection; migrations use the standard Django command API, no fake. If any step fails, keep writers stopped and report the exact error/plan; no automatic rollback/restoration.

<!-- BEGIN PHASE531_APPLY -->
```bash
set -euo pipefail
umask 077
: "${AWIM_BACKUP_DIR:?Export exact fresh backup directory first}"
test "$(git rev-parse --show-toplevel)" = '/Users/saman/Desktop/Tech/Programming/Ai Coding/ProMax AI/AWIM_onlineshop'
test "$(git branch --show-current)" = feature/v2-motion-marketplace
test "$(git rev-parse HEAD)" = ace3ffbe6be16ec70619b7d1af5f1b32fb3c157d
test -z "$(git diff --cached --name-only)"
(cd "$AWIM_BACKUP_DIR" && shasum -a 256 -c SHA256SUMS)
project=greenjewelry-onlineshopproject
container=$(docker compose -p "$project" ps -q db)
test "$(docker inspect -f '{{.Name}}' "$container")" = /greenjewelry-onlineshopproject-db-1
test "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/var/lib/postgresql/data"}}{{.Name}}{{end}}{{end}}' "$container")" = greenjewelry-onlineshopproject_postgres_data
uv run --locked python manage.py sqlmigrate payments 0004 --settings=config.settings.development | cmp - "$AWIM_BACKUP_DIR/payments-0004.sql"
uv run --locked python manage.py sqlmigrate reviews 0009 --settings=config.settings.development | cmp - "$AWIM_BACKUP_DIR/reviews-0009.sql"
uv run --locked python manage.py shell --settings=config.settings.development <<'PY'
import json, os
from pathlib import Path
from importlib import import_module
from django.core.management import call_command
from django.db import connection, transaction
from django.db.migrations.executor import MigrationExecutor
from scripts.verification.fingerprint import migration_fingerprint
from apps.payments.models import PaymentAttempt
root=Path(os.environ['AWIM_BACKUP_DIR'])
before=json.loads((root/'before.json').read_text())
assert migration_fingerprint(exclude_fields={'merchant_fingerprint'}) == before
with connection.cursor() as c:
    c.execute('select current_database(), system_identifier from pg_control_system()')
    assert c.fetchone() == ('green_jewelry',7714222304223326245)
    c.execute("select count(*) from pg_stat_activity where datname=current_database() and pid<>pg_backend_pid() and backend_type='client backend'")
    assert c.fetchone()[0] == 0
    def guards():
        c.execute("select tgname,tgrelid::regclass::text,tgenabled,pg_get_triggerdef(oid) from pg_trigger where tgname in ('gj_payment_guard','gj_receipt_guard','gj_review_order_invalidation','gj_review_reservation_invalidation') order by tgname")
        result=c.fetchall()
        assert len(result)==4 and all(r[2]=='O' for r in result)
        c.execute("select pg_get_functiondef('gj_payment_guard()'::regprocedure)")
        return result,c.fetchone()[0]
    def financial_constraints():
        c.execute("select conname,pg_get_constraintdef(oid) from pg_constraint where conrelid='payments_paymentattempt'::regclass order by conname")
        constraints=c.fetchall()
        c.execute("select indexname,indexdef from pg_indexes where tablename='payments_paymentattempt' order by indexname")
        return constraints,c.fetchall()
    old_guards=guards(); old_constraints=financial_constraints()
    c.execute("SET lock_timeout='5s'"); c.execute("SET statement_timeout='60s'")
e=MigrationExecutor(connection)
assert [(m.app_label,m.name,b) for m,b in e.migration_plan(e.loader.graph.leaf_nodes())] == [('payments','0004_paymentattempt_merchant_fingerprint',False),('reviews','0009_commercial_payment_evidence',False)]
call_command('migrate',interactive=False)
e=MigrationExecutor(connection)
assert not e.migration_plan(e.loader.graph.leaf_nodes())
with transaction.atomic():
    with connection.cursor() as c:
        c.execute('SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY')
        assert guards()==old_guards and financial_constraints()==old_constraints
        c.execute("select data_type,character_maximum_length,is_nullable,column_default from information_schema.columns where table_schema='public' and table_name='payments_paymentattempt' and column_name='merchant_fingerprint'")
        assert c.fetchone()==('character varying',64,'NO',None)
        c.execute("select pg_get_functiondef('gj_invalidate_review_eligibility()'::regprocedure)")
        actual=c.fetchone()[0].split('$function$',2)[1].strip()
        expected=import_module('apps.reviews.migrations.0009_commercial_payment_evidence').SQL.split('$$',2)[1].strip()
        assert actual==expected
        assert PaymentAttempt.objects.count()==16 and not PaymentAttempt.objects.exclude(merchant_fingerprint='').exists()
after=migration_fingerprint(exclude_fields={'merchant_fingerprint'})
(root/'after.json').write_text(json.dumps(after,sort_keys=True))
assert after==before, 'Historical records or media differ; keep writers stopped'
print('PASS: all historical fields and media, 16 empty merchant bindings, unchanged constraints/guards, exact new review function')
PY
uv run --locked python manage.py migrate --plan --settings=config.settings.development
uv run --locked python manage.py check --settings=config.settings.development
uv run --locked python manage.py makemigrations --check --dry-run --settings=config.settings.development
cmp "$AWIM_BACKUP_DIR/before.json" "$AWIM_BACKUP_DIR/after.json"
printf '%s\n' 'PASS: Phase 5.3 migration preservation; retain backup and report output before further phase'
```
<!-- END PHASE531_APPLY -->

### Owner-local isolated production image runtime check

<!-- BEGIN PHASE531_RUNTIME -->
```bash
set -euo pipefail
docker build -t awim-phase531-verification:local -f deploy/Dockerfile .
docker run --rm --network none --entrypoint python \
  -e DJANGO_SETTINGS_MODULE=config.settings.production \
  -e DJANGO_SECRET_KEY=synthetic-runtime-only \
  -e OTP_DIGEST_SECRET=synthetic-runtime-otp-secret-0000000000 \
  -e DJANGO_ALLOWED_HOSTS=example.test -e POSTGRES_PASSWORD=synthetic-unused \
  -e POSTGRES_DB=unused -e POSTGRES_HOST=127.0.0.1 \
  -e DJANGO_TRUST_UNIX_PROXY=1 -e SMS_MODE=disabled \
  -e KAVENEGAR_NETWORK_ENABLED=0 -e ZARINPAL_NETWORK_ENABLED=0 \
  -e PUBLIC_INDEXING_ENABLED=0 awim-phase531-verification:local -c '
import os, django
from django.core.exceptions import ImproperlyConfigured
from django.db import connections
from django.conf import settings as s
from config.settings.payment import production_payment_config
assert os.getuid()==10001 and os.getgid()==10001
django.setup()
from apps.payments.gateway import configured_provider
from pathlib import Path
assert s.PAYMENT_MODE=="disabled" and not s.PAYMENT_ALLOW_MOCK and configured_provider() is None
assert s.SMS_MODE=="disabled" and not s.KAVENEGAR_NETWORK_ENABLED and not s.ZARINPAL_NETWORK_ENABLED
assert not s.PUBLIC_INDEXING_ENABLED and s.OTP_TRUST_UNIX_PROXY
assert s.SECURE_PROXY_SSL_HEADER==("HTTP_X_FORWARDED_PROTO","https")
assert s.DATABASES["default"]["OPTIONS"]["options"].endswith("allow_test_review_payments=off")
assert Path("apps/payments/migrations/0004_paymentattempt_merchant_fingerprint.py").is_file()
assert Path("apps/reviews/migrations/0009_commercial_payment_evidence.py").is_file()
assert Path("locale/fa/LC_MESSAGES/django.mo").is_file()
os.environ["PAYMENT_MODE"]="mock"
try: production_payment_config()
except ImproperlyConfigured: pass
else: raise AssertionError("Production mock accepted")
os.environ.update(PAYMENT_MODE="production",ZARINPAL_MERCHANT_ID="11111111-1111-1111-1111-111111111111",ZARINPAL_CALLBACK_URL="https://example.test/payments/callback/")
assert production_payment_config()["ZARINPAL_NETWORK_ENABLED"] is False
assert all(c.connection is None for c in connections.all())
print("PASS: isolated Phase 5.3 production configuration, mock prohibited, providers disabled, proxy and migration assets, no DB connection")'
```
<!-- END PHASE531_RUNTIME -->

Recommendation: reviewed migrations suitable for separately authorized controlled development rollout after verified backup, with no commercial activation. Runtime image check pending; actual provider eligibility, commercial connectivity and live compatibility remain outstanding. Nothing staged or committed; original migrations unapplied; Phase 5.4 not started.

## Phase 5.3 final technical acceptance and controlled migration rollout (2026-12-20)

Owner-local final regression: 508 PostgreSQL (49.84s), 81 browser (139.76s), 5 JavaScript, 594 complete-suite passes, zero reported failures. Additional targeted migration compatibility passed independently. 947 translations, zero untranslated/fuzzy.

Owner-local isolated image `awim-phase531-verification:local`: 34/34 build steps in 1.2s; manifest list SHA-256 `c87de2e054d350f6c9ad43bd60248a02941edd5f3238cf9cb1f4cf757031f19e`, configuration SHA-256 `fd530aa8fae8389d5e940d89c28ab2cedfada5efe9c9c2b32c42548afcda3e6b`. PASS: isolated Phase 5.3 production configuration, mock prohibited, providers disabled, proxy and migration assets, no DB connection. Synthetic credentials, networking disabled, no deployed service or real provider verification.

Fresh backup `/Users/saman/awim-phase531-backup.KZQKq8l0`: development.dump 220 KB, media.tar.gz 6.2 MB, before.json 4.6 KB, payments-0004.sql 266 B, reviews-0009.sql 4.4 KB, SHA256SUMS 407 B. All five evidence checksums passed, six initial files mode 600, database/media readability verified; no full restoration rehearsal. Original pipe-based Bash execution stopped after Docker Compose identity command despite initial safety assertions passing. Docker Compose can consume the pipe's script stdin. Owner successfully extracted the block to a temporary file and executed with stdin redirected from `/dev/null`. The exact original assertions were preserved.

For any future separately authorized documented block, extract to a temporary file first (example for historical backup block; **do not repeat completed backup/migration**):

```zsh
SCRIPT=$(mktemp /tmp/awim-phase531-backup.XXXXXXXX)
awk '/BEGIN PHASE531_BACKUP/{p=1;next} /END PHASE531_BACKUP/{p=0} p && !/^```/{print}' docs/awim/phase-5.md > "$SCRIPT"
bash -n "$SCRIPT"
bash "$SCRIPT" </dev/null
```

The same extraction pattern applies to APPLY and RUNTIME with their respective marker names. The apply block requires separately exported exact backup directory and authorization. Never pipe a script containing Docker Compose commands directly to Bash stdin. These Phase 5.3 blocks are retained for historical evidence, not to rerun.

Owner applied payments.0004 and reviews.0009 successfully. Zero pending migrations; all historical fields and media preserved, all 16 historical merchant fingerprints initialized empty, constraints/indexes and guard attachments unchanged, exact replacement review function verified, Django checks and migration consistency passed, pre/post projected fingerprints equal, exit status 0. PASS: Phase 5.3 migration preservation; retain backup and report output before further phase. Phase 5.3 technically accepted; commercial activation pending.

## Phase 5.4 — commercial shipping readiness (2026-12-20)

Actual root/branch `feature/v2-motion-marketplace` / HEAD `ace3ffbe6be16ec70619b7d1af5f1b32fb3c157d` verified, empty index. Initial 25 modified + 10 new = 35 intended files, four historical audit files excluded. Fresh read-only post-migration fingerprint `/tmp/awim-54-before.json` includes all columns, including English content and the merchant fingerprint; 39 business tables, 507 media files, none missing. Original database green_jewelry cluster 7714222304223326245, original Compose/volume confirmed by owner Phase 5.3 rollout. No pending migrations, historical 16 merchant bindings empty. Preserve historical backup separately.

### Existing architecture and development configuration

`apps/shipping/models.py`: unique province, unique city within province, active flags, one-to-one province and city rates with enabled state, nonnegative integer Toman fee, nullable nonnegative free threshold and optional estimate. `apps/shipping/services.py`: active province/city mandatory; city rate takes precedence even when disabled; absent city rate falls back to province, missing/disabled selected rate fails closed. Threshold is compared to discounted merchandise subtotal (before shipping), inclusive; null means no threshold, zero means free, zero fee is valid. `apps/accounts/forms.py` handles dependent city choice and rejects mismatched/inactive destinations; a saved address without enabled shipping may be retained, but checkout blocks with localized error. `apps/orders/services.py` recalculates server-authoritative totals at review and commit, locks shipping configuration SHARE and product/variant/user rows, verifies session quote digest, creates immutable shipping/address/price snapshots under transaction. Payment attempt reads immutable order total; provider conversion once at boundary. Existing payment retry/stock/reconciliation untouched. `templates/components/checkout_totals.html` renders Toman and free indicator; checkout estimate label, localized error, responsive/ordinary form fallbacks. Geography and estimate are owner-entered business content; optional estimate blank shows localized Not announced; approved bilingual estimate text can be entered in existing single field, no invented translation or delivery promise. Order confirmation/history uses immutable charge; tracking number available in order detail.

Read-only actual development configuration (not approved commercial tariffs): two active provinces, four active cities, one province rate, two city rates. Tehran province and Tehran/Ray active but no configured rate, unsupported. Kurdistan active province rate 50,000 Toman, free threshold 500,000, estimate blank. Saqqez override 30,000 Toman, threshold 500,000, estimate blank. Sanandaj override 100,000 Toman, threshold null, estimate blank. All three existing rate rows enabled. No changes to these records. Nationwide geography incomplete; approved commercial destinations must be deliberately configured. Existing `load_sample_geography` command only development samples; use admin for approved launch destinations, no automatic commercial import.

### Targeted implementation and coverage

Existing calculation design adequate; no service, payment or schema change required. Confirmed admin forms lacked explanation of inclusive discounted threshold and disabled city override semantics. Added localized form help in `apps/shipping/admin.py` for shared threshold and city enabled field (form-only, no migration); no layout change. Two new translated messages. Focused five cases passed in 1.80s: both languages' active/missing destination validation, city override precedence/fallback and zero threshold, discounted exact threshold versus one below, browser fee manipulation rejected by authoritative totals, immutable order fee after rate change, payment retry original amount and exact Rial conversion, Persian admin help and nonnegative form validation. Existing tests cover invalid province/city combinations, stale cart price/quantity/address/product changes, concurrent configuration changes/removals/checkout, disabled city override, free threshold, fulfillment/tracking/ownership, immutable financial fields, and mobile/browser shipping and bilingual checkout. All new data isolated in PostgreSQL test DB.

### Owner operating guide and outstanding business decisions

Use authorized Django admin (Persian labels). In shipping Provinces/ Cities, add approved domestic geography and keep inactive or absent unsupported destinations. Configure Province rates for default fee; enabled only when shipping arrangement confirmed. Add City rates only for genuine exceptions; disabled city override blocks shipment even when province enabled; deleting an override restores province fallback if available (ensure deliberate policy). Disabling a province rate does not override an enabled city-specific rate; deactivate the province to block every city. Set fee in integer Toman, leave free threshold blank for no subtotal waiver, set approved threshold if offered, zero threshold/fee means free. Leave estimate blank until confirmed; enter concise approved Persian/English text as needed, avoid unsupported promises. Do not edit historical order snapshots. Changes affect subsequent quotes; stale order confirmation must be reviewed again; existing created order and retries retain original fee. Staff record tracking in existing Orders admin tracking field after carrier acceptance; authorized fulfillment transitions pending→confirmed→processing→shipped→delivered, existing paid evidence and consumed reservations required, tracking required before shipped. Customer order details show tracking. No logistics integration required for initial manual dispatch.

Owner decisions before commercial shipping activation: dispatch origin; supported provinces/cities and remote exclusions; contracted/manual carrier and tracking process; approved province fees and city exceptions; whether free shipping offered and exact thresholds; realistic dispatch/delivery estimates; responsible fulfillment operator and handling failed deliveries/refunds. Use only approved business decisions through admin. No international shipping, pickup, courier API, live rate or labels/warehouse features. Commercial fees and geography remain unapproved and unchanged.

### Final Phase 5.4 verification

Complete PostgreSQL non-browser regression **514 passed in 51.33s** (previous 508 + one Phase 5.3.1 targeted migration case + five new shipping cases). JavaScript **5 passed**. Managed Chrome full-suite attempt failed at startup before application assertions (TargetClosedError, SIGABRT, kill EPERM, 2.50s); 81 collected, owner-local command `uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short`. 519 successful complete-suite executions currently verified; no reported application test failure. Ruff lint/format (194 files), Django testing and development checks, migration consistency, dependency lock, compiled translation byte comparisons and Git whitespace passed. 899 Django + 50 JavaScript = **949 translated**, zero untranslated/fuzzy.

Read-only final original DB fingerprint including every current column exactly matches fresh Phase 5.4 reference (39/39 tables, all 507 media files). 8 departments, 0 children, 39 published, 6 archived, 45 total, 0 selling-enabled, Gifts #305 archived, 11 optional English fields all empty; all commercial and authentication record fingerprints unchanged. 17 orders, 18 items, 18 reservations, 16 payments, 3 reviews, 3 revisions, 9 moderation records, 1 reply. No new migrations, zero pending. No shipping records written; no external provider services activated.

Cumulative implementation scope: 26 modified + 10 new = 36 expected files, zero deletions; new tracked path relative to Phase 5.3 scope `apps/shipping/admin.py`. Other Phase 5.4 modifications within existing scope `tests/test_orders.py`, `locale/fa/LC_MESSAGES/django.po`, `locale/fa/LC_MESSAGES/django.mo`, this documentation. Four historical audit outputs preserved and excluded. Empty index. Technically implemented and isolated regression verified; acceptance pending owner browser verification and review. Commercial shipping configuration and external provider activation remain separate owner-approved requirements. Phase 5.5 not started.

## Phase 5.4 technical acceptance (2026-12-21)

Owner-local complete Chrome regression 81 passed in 130.61s. PostgreSQL 514 passed in 51.33s, JS 5 passed; **600 complete-suite passes, zero reported failures**. The increase from 508 to 514 PostgreSQL comprises five Phase 5.4 shipping cases plus one previously independent Phase 5.3.1 migration-compatibility case now included in the full suite. 949 translated messages, zero untranslated/fuzzy. Ruff, Django checks, migration consistency, dependency lock, compiled translation and whitespace checks passed. 39/39 complete-schema business-table fingerprints and 507/507 media files preserved, zero new/pending migrations or dependencies, original rates unchanged. Phase 5.4 technically accepted; commercial shipping policy still awaits owner decisions.

## Phase 5.5 — integrated commercial purchase verification (2026-12-21)

Actual root/branch `feature/v2-motion-marketplace` / HEAD `ace3ffbe6be16ec70619b7d1af5f1b32fb3c157d` verified, empty index. Initial 26 modified + 10 new = 36 intended files; four historical audit files excluded. Fresh complete-schema read-only fingerprint `/tmp/awim-55-before.json` captured with original green_jewelry cluster 7714222304223326245: 39 business tables, 507 media files, 36 OTP challenges, four users; all accepted historical record counts present. Preserve separate verified Phase 5.3 backup.

### Integrated evidence and scope

Existing component coverage: `test_customer_accounts.py`, `test_kavenegar.py` (normalization, invalid/expired/superseded OTP, cooldown, network/mobile limits, session-bound use, concurrent verification, failure and redaction); `test_shopping.py`, `test_storefront.py` (guest/auth merge, ownership, CSRF, simple/variable variants, quantity/price/availability, archived, insufficient stock); `test_orders.py` (destination, rate precedence and threshold, discount, stale quote, tampered amount, immutable snapshots, competing stock, duplicate checkout, reservation expiry, rollback, tracking, admin permission and transitions); `test_payments.py`, `test_zarinpal_production.py`, `test_payment_transport.py`, `test_zarinpal.py`, `test_payment_defaults.py` (mock and simulated production/sandbox provider contract, configuration, rejection/timeout/ambiguity, invalid/missing callback and authority, code 101 evidence, amount/merchant/reference conflicts, concurrency and late reconciliation); `test_reviews.py` (eligibility, moderation, ownership, replacement/invalidation, production GUC isolation, database guard and historic records). Existing browser suite includes guest OTP checkout, ordinary/no-JS purchase, desktop/mobile responsive checkout, shipping variants, stale quote reconfirmation, mock payment and review, bilingual checkout. These are mock payment browser journeys; no new external-navigation browser test needed because the production transport boundary is covered by the following new server-integrated tests. No browser-accessible production bypass.

Four new PostgreSQL cases in `tests/test_commercial_purchase.py`, **4 passed in 2.24s**. Two connected journeys (FA and EN) use Django client actual views, synthetic published variable/simple product fixtures, guest multi-line cart and quantity update, pre-existing cart, real OTP acceptance/incorrect code and login, merge, checkout destination and city override, discount and order snapshot, duplicate submission, payment request and callback, inventory finalization, order history, review before delivery, staff login separate from customer, actual order admin action/inline tracking and shipment actions, actual review moderation. Kavenegar AND Zarinpal use actual stdlib transport code with only the HTTPSConnection constructor intercepted to return host-specific simulated responses; no external connections, credentials synthetic, no original DB operations. The two languages check actual localized result messages. English scenario includes verification timeout, unresolved order message and explicit operator reconciliation with sufficient 101 evidence; Persian scenario code 100. Both use a synthetic 600 Toman subtotal minus 40 discount plus 50 city fee = 610 Toman and exactly 6100 Rial in each provider request/verification, converted once from the immutable Toman amount. Callback anonymous and replay safe. Both consume two reserved lines exactly once; request contains trusted callback and explicit IRR, durable merchant binding verified. Real order, payment and review constraints exercised. Additional tests: command reconciliation racing anonymous callback on independent PostgreSQL connections and no I/O transaction locks, plus duplicate authority collision during local persistence after accepted provider request, preserving unresolved obligation and blocking repeat. No application behavior changes required by these tests. No external provider networking or public gateway navigation.

### Operational readiness

Existing `expire_orders --dry-run` then `expire_orders` handles pending expiry; reservation availability already filters expired timestamps even before cleanup. Existing concurrency tests cover repeated expiration, cancellation, verification/inventory operations, limited stock; schedule expiry cleanup every 1–5 minutes during deployment, configure alerts/retry on job failure. `cleanup_otp --dry-run` then `cleanup_otp` retains security windows (default 7 days); schedule daily and preserve scope locks. `otp_status` provides read-only diagnostics. Authorized operator inspects unresolved/reconcile payment queue and uses `reconcile_payment <attempt-uuid>` for inspection, `--verify` only under approved provider connectivity and matching merchant/authority; no blind retries, no manually marking paid, unresolved no-authority investigate with provider, verified but unfulfillable requires controlled financial investigation. Manual tracked dispatch via Orders admin. Existing health liveness and DB readiness checks passed, production runtime Phase 5.3 accepted with providers disabled, private proxy verified Phase 5.2. Backup archive readability/checksum verified but full restoration rehearsal still an operational deployment prerequisite; configure private scheduled backups, restore rehearsal in isolated environment and monitoring. No additional workers or infrastructure introduced. Existing `docs/deployment-runbook.md` maintenance recommendations remain applicable. Daily/periodic jobs, alerting, shipping and commercial provider configuration require owner/deployment decisions; no real service activation. Phase 5.5 only adds test source and documentation, so prior runtime verification remains relevant to unchanged application configuration; final image packaging can be checked in Phase 5.6.

### Final regression and acceptance matrix

Complete PostgreSQL non-browser regression **518 passed in 56.05s**, JavaScript **5 passed (62 ms)**. No failures or skips in successful suites. Four new cases included, no double count. **523 verified complete-suite executions**. Managed Chrome startup failed before any application assertion, TargetClosedError/SIGABRT/kill EPERM (11.88s), 81 tests collected; owner-local full browser command `uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short`. Prior Phase 5.4 81 browser passes remain contextual evidence for unchanged application; Phase 5.5 fresh browser run unverified. Ruff lint/format (195 files), Django testing/development checks, migration consistency, dependency lock, compiled catalog byte verification, Git whitespace passed. 899 Django + 50 JS = 949 translated, zero untranslated/fuzzy. No new dependencies, migrations, production code, provider configuration or assets. No production image rebuild needed for this test/documentation-only phase. Final full-schema fingerprint exactly matches fresh baseline: 39/39 tables, all 507 media files, 8 categories, 0 children, 45 products (39 published, 6 archived, 0 selling-enabled, #305 archived), 17 orders, 18 items, 18 reservations, 16 payments with blank merchant binding, 3 reviews, 3 revisions, 9 moderation records, 1 reply. Zero pending migrations; no original DB or media modifications.

| # | Acceptance item | Status | Evidence |
|---|---|---|---|
| 1 | Product and variant selection | PASS | Connected variable detail and selected discounted price; storefront suite |
| 2 | Guest cart | PASS | Connected multi-line add and quantity update |
| 3 | OTP authentication | PASS | Simulated HTTP acceptance, invalid code then valid session; existing negative tests |
| 4 | Cart merging | PASS | Existing authenticated line plus guest lines, exact quantities |
| 5 | Address validation | PASS | Actual address form/selection, existing invalid geography coverage |
| 6 | Shipping calculation | PASS | City override, discounted threshold and component suite |
| 7 | Checkout total integrity | PASS | 610 Toman authoritative despite manipulated values |
| 8 | Order creation | PASS | Repeated confirmation yields single order |
| 9 | Inventory reservation | PASS | Two active reservations before provider initiation |
| 10 | Production payment initiation | PASS | Synthetic HTTP request, trusted redirect, no external navigation |
| 11 | Merchant identity | PASS | Exact SHA-256 binding; changed merchant blocked in existing tests |
| 12 | Authoritative verification | PASS | 100 success and matching 101 recovery through actual transport |
| 13 | Payment and inventory finalization | PASS | Both lines consumed, stock decremented exactly once |
| 14 | Duplicate and concurrent protection | PASS | Anonymous replay, callback/command race, existing stock and payment race tests |
| 15 | Payment failure recovery | PASS | Timeout uncertainty, persisted authority conflict, existing failure matrix |
| 16 | Financial reconciliation | PASS | Authorized command recovers explicit evidence, idempotent terminal states |
| 17 | Order confirmation | PASS | Localized paid result in both connected cases |
| 18 | Customer order history | PASS | Owner sees order in actual history |
| 19 | Administrative fulfillment | PASS | Separate staff login and actual admin actions |
| 20 | Shipment tracking | PASS | Existing admin edit and actual customer detail |
| 21 | Verified-purchase reviews | PASS | Before delivery, actual customer form and moderation; test evidence isolated |
| 22 | Persian customer experience | PASS | Connected FA HTTP views and localized result, prior browser acceptance |
| 23 | English customer experience | PASS | Connected EN HTTP views including unresolved and recovered result |
| 24 | Desktop/mobile usability | BLOCKED | Prior Phase 5.4 browser accepted; fresh managed Chrome startup blocked |
| 25 | Activation safeguards | PASS | Existing configuration tests, accepted unchanged isolated runtime, synthetic transport only |
| 26 | Original database preservation | PASS | 39/39 full-schema table hashes |
| 27 | Media preservation | PASS | Complete 507-file fingerprint |
| 28 | Migration consistency | PASS | No changes detected and no pending migrations |
| 29 | Complete regression verification | BLOCKED | 518 PostgreSQL + 5 JS passed; fresh 81 browser assertions pending |
| 30 | Operational readiness | BLOCKED | Commands and health tests verified; deployment scheduling, monitoring and isolated restore rehearsal pending |

27 PASS, 3 BLOCKED, no FAIL or NOT APPLICABLE. Technical implementation unchanged; owner-local browser acceptance required. Operational setup and commercial activation remain separate deployment/business requirements. No real SMS or payments, no original shipping records changed, no deployment or staging, Phase 5.6 not started.

### Exact cumulative Phase 5 inventory

26 modified, 11 new, zero deleted, 37 intended paths. Four historical audit outputs preserved and excluded. Empty index. Only new path since Phase 5.4 is the integrated test; existing documentation updated.

Modified:

- `.env.example`
- `apps/accounts/otp.py`
- `apps/accounts/views.py`
- `apps/notifications/sms.py`
- `apps/orders/views.py`
- `apps/payments/evidence.py`
- `apps/payments/gateway.py`
- `apps/payments/models.py`
- `apps/payments/services.py`
- `apps/payments/transport.py`
- `apps/payments/views.py`
- `apps/payments/zarinpal.py`
- `apps/shipping/admin.py`
- `config/settings/base.py`
- `config/settings/development.py`
- `config/settings/production.py`
- `config/settings/testing.py`
- `locale/fa/LC_MESSAGES/django.mo`
- `locale/fa/LC_MESSAGES/django.po`
- `templates/orders/detail.html`
- `templates/payments/callback.html`
- `tests/test_orders.py`
- `tests/test_payment_defaults.py`
- `tests/test_payments.py`
- `tests/test_reviews.py`
- `tests/test_stage3.py`

New:

- `apps/payments/management/__init__.py`
- `apps/payments/management/commands/__init__.py`
- `apps/payments/management/commands/reconcile_payment.py`
- `apps/payments/migrations/0004_paymentattempt_merchant_fingerprint.py`
- `apps/reviews/migrations/0009_commercial_payment_evidence.py`
- `config/settings/payment.py`
- `config/settings/sms.py`
- `docs/awim/phase-5.md`
- `tests/test_commercial_purchase.py`
- `tests/test_kavenegar.py`
- `tests/test_zarinpal_production.py`

## Phase 5.5 final acceptance (2026-12-21)

Owner-local complete Chrome regression **81 passed in 135.09s**. Combined with 518 PostgreSQL (56.05s) and 5 JS, **604 complete-suite passes**. Zero reported failures; four focused cases included in 518. Owner formally accepted. The managed Chrome launch failure remains historical context. Matrix items 24 (desktop/mobile) and 29 (complete regression) now PASS; item 30 deployment operations still requires scheduling/monitoring/restore rehearsal during Phase 7. Phase 5.5 technically accepted.

## Phase 5.6 — final commercial integration acceptance (2026-12-21)

Actual root and origin verified (AWIM_onlineshop), branch `feature/v2-motion-marketplace`, full HEAD `ace3ffbe6be16ec70619b7d1af5f1b32fb3c157d` (Implement AWIM bilingual storefront and final commercial readiness), matching Phase 4 accepted checkpoint and cumulative Phase 5 start. Initial 26 modified, 11 new, zero deleted = 37 intended paths, four historical audit files excluded; no staged changes. Direct write verified by documentation update. Fresh read-only full-schema fingerprint `/tmp/awim-56-before.json` matches Phase 5.5 baseline exactly: 39 tables and 507 media files, original green_jewelry cluster 7714222304223326245. No provider credentials accessed, no live interactions or original DB writes. Previous backup preserved.

### Delivered capability and evidence inventory

| Capability | Actual implementation | Evidence and technical acceptance |
|---|---|---|
| Iranian mobile normalization | accounts/mobile.py, forms.py, User constraint | mobile/account tests, canonical ASCII domestic; PASS |
| OTP generation, expiry, resend and limits | accounts/otp.py, OTP models, settings/base.py | 5-digit secure random, HMAC, 120s TTL, 60s resend, 5 mobile/20 network sends per hour, 5 failures/challenge and 10/mobile/hour; account/Kavenegar tests; PASS |
| OTP session and checkout handoff | accounts/views.py, session.py, cart/services.py | session binding, one-use lock, safe next, guest merge, independent staff sessions, integrated journeys; PASS |
| Kavenegar adapter/config/errors | notifications/sms.py, config/settings/sms.py | actual HTTPS adapter mock wire, fixed host, verified TLS, response validation, fail closed, redaction regression and isolated proxy run; PASS simulated |
| Payment initiation, provider request/redirect | payments/gateway.py, zarinpal.py, transport.py, services.py, views.py | immutable order amount, stored attempt and merchant hash, provider/environ binding, trusted origin, strict transport tests; PASS simulated |
| Callback and authoritative verify | payments/views.py, zarinpal.py, services.py | strict callback shape, positive ref, original amount/authority, code100/101 matrix, timeout/replay/cancel tests; PASS simulated |
| Financial reconciliation and local persistence failure | payments/services.py, management/commands/reconcile_payment.py | unknown blocks new request, late verified funds retained, conflicting reference rollback, callback/operator race, persistence conflict test; PASS simulated |
| Financial guards and staff access | payments/models.py, migrations/0002 and 0004, admin.py, orders/services.py | immutable financial/merchant fields, unique references/blocking attempt, read-only admin, permission and race tests; PASS |
| Shipping eligibility, rate and address | shipping/models.py, services.py, admin.py, accounts/forms.py | city override, inactive/missing rejection, discounted inclusive threshold, stale quote, localized admin help; PASS; real shipping policy pending |
| Cart, checkout, immutable order and inventory | cart/services.py, orders/services.py, views.py, history guards | server total, locked re-quote/digest, consumed reservation, duplicate confirmation and limited-stock race, integrated journeys; PASS |
| Customer history, fulfillment/tracking | orders/views.py, services.py, admin.py, templates/orders/detail.html | actual staff actions, paid consumed reservation gate, customer ownership/order history; PASS |
| Commercial purchase reviews | payments/evidence.py, reviews/services.py, admin.py, migration 0009 | production-only evidence when test disabled, eligible after payment before delivery, invalidation/replacement, admin moderation tests; PASS |
| Bilingual UX | existing templates, gettext catalogs, localization/session JS | connected FA/EN and owner-local complete browser 81; PASS |

Phase 5.1 audit accepted; 5.2 Kavenegar implementation and isolated proxy verification accepted; 5.3 Zarinpal implementation, isolated production configuration, migration safety and original controlled rollout accepted; 5.4 shipping technical verification accepted (policy pending); 5.5 integrated verification owner accepted; 5.6 consolidated audit and commit prep only. Historical subphase evidence above retained.

### Financial integrity review

Order/cart/catalog amounts are integer Toman (IRT internal), effective item price/quantity and discounts derived on server, inclusive free threshold compares discounted merchandise subtotal, selected shipping fee appended to net subtotal. `orders.services.review/create_order` recalculates under user/product/variant and SHARE shipping locks and validates quote digest; immutable snapshots and historical financial guards preserve charges despite later pricing/rate changes. `payments.services.initiate` takes durable `order.total`, not client amount; attempt immutable order/amount/currency/provider/environment/merchant hash, unique authority/reference and blocking attempt constraint. `zarinpal.SandboxAdapter.amount` multiplies integer Toman ×10 once on each request/verify boundary; request explicitly IRR, verify original Rial amount and authority. Rechecked official [currency](https://www.zarinpal.com/docs/paymentGateway/moreFeatures/currency), [request/verification](https://www.zarinpal.com/docs/paymentGateway/connectToGateway) and [inquiry](https://www.zarinpal.com/docs/paymentGateway/otherMethods/Inquiry) 2026-12-21. Callback OK/NOK untrusted; authoritative response only. Code100 positive reference and verified immutable request; code101 requires explicit matching amount and authority plus positive reference, merchant config bound, returned merchant if available checked. Incomplete 101/inquiry/timeout remains unresolved, no false success. Atomic finalization locks order/product/variant/reservations, verifies active reservation and stock, deducts once, consumes reservation and records paid. Reference conflict rolls back stock/order; concurrent callbacks and reconciliation recheck terminal attempt; local persistence collision leaves blocking unknown attempt. Late authoritative funds remain reconcile and do not reopen cancelled/expired order. Test evidence excluded for production reviews/fulfillment. Integrated tests used 600 subtotal –40 discount +50 shipping =610 Toman /6100 Rial. Existing financial rollback, concurrency, immutable snapshot, tampered browser total tests passed. No confirmed material financial integrity defect identified in this targeted review. Actual provider response variants, minimum/account limits, live cancellation/refunds and settlement remain Phase 7 gates; no automated refund or manually certified success. Privileged direct SQL remains a trusted operational boundary; DB predicates are not external provider authentication.

### Targeted commercial security review

| Severity | Finding / boundary | Evidence and disposition |
|---|---|---|
| Critical | No confirmed defect found in reviewed Phase 5 scope | No live provider or public deployment/infrastructure penetration test performed |
| High | No confirmed defect found in reviewed Phase 5 scope | Production mock/console isolation, immutable payment guards and owner scope tested |
| Medium | Public callback with valid unresolved authority can initiate verification repeatedly (potential provider/availability load) | `payments.views.callback` checks authority/merchant, terminal replay is no-op; provider I/O bounded per socket operation, no retries. Phase 7 edge abuse/rate-limit and monitoring review required; no demonstrated unauthorized payment transition |
| Medium | Provider connectivity, callback TLS/domain, operational credential/access control and privacy/retention require production validation | Current TLS fixed hosts, sensitive-variable and POST redaction, sanitized exceptions, disabled flags, private Unix proxy and secure cookies tested. Production account eligibility and logs/egress/role review in Phase 7 |
| Low | Per-socket timeout and response limit do not establish total request deadline; uncertainty needs operational handling | Both adapters bounded, no redirects or automatic retries, rate-counted OTP and blocking payment obligations; monitor timeout/queue, investigate authoritatively |
| Informational | User/OTP security and staff boundary | HMAC-SHA256 digest, secure random, lock/expiry/cooldown limits, network IP proxy trust only over private Unix boundary, CSRF, safe redirect, customer backend separate from password staff, secure production cookies. Owner-local isolated proxy and tests verify intended boundary; future public network topology must match |
| Informational | Personal and financial data access | Owner-scoped address/order/review queries, permission-checked fulfillment/moderation, payment admin read-only, no raw card/response persistence, masked public identities, no OTP/merchant secrets in expected transport errors. Infrastructure/log/backup access policies must be finalized before launch |

Targeted source/automated review only, no independent penetration test or security certification. No production source changes required for this closure. Phase 7 security/performance, provider account/contract and operational gates remain mandatory.

### External provider acceptance classification

| Evidence | Kavenegar | Zarinpal |
|---|---|---|
| Application-side implementation | Complete | Complete |
| Automated simulated verification | PASS | PASS |
| Actual provider connection and contract validation | Pending Phase 7.3 | Pending Phase 7.4 |
| Real OTP/handset delivery | Unverified | Not applicable |
| Real financial transaction | Not applicable | Unverified |
| Merchant settlement | Not applicable | Unverified |
| Production credential/account configuration | Unverified, disabled by default | Unverified, disabled by default |

No keys requested, no provider records created, no real SMS or transactions. Eligible authorized account holder and separate authorization required for commercial activation. Mandatory live acceptance gates and current roadmap are recorded in [development roadmap](../development-roadmap.md#mandatory-phase-7-gates) and [production runbook](../deployment-runbook.md#current-awim-production-readiness-checkpoint--phase-56-2026-12-21). Phase 4 established accelerated AWIM 0–8 sequence, older Green Jewelry MVP 0–10 phase numbering differs and is preserved as history. No Phase 6 work begun.

### Final regression, preservation and commit preparation

Fresh managed PostgreSQL non-browser suite **518 passed in 54.27s**, JS **5 passed in 61.66ms**. Owner-local complete browser **81 passed in 135.09s** from Phase 5.5, accepted for unchanged browser-facing application (81 independently collected). **604 complete-suite passes, zero reported failures/skips**, no focused double-count. Ruff lint/format (195 files), Django testing/development checks, migration consistency, uv lock check, npm installed dependency consistency, production frontend asset build (Tailwind 4.3.5, 55ms; nonfatal npm unknown http-proxy config warning), translation compilation/byte match (899 Django + 50 JS = 949 translated, zero untranslated/fuzzy) and Git whitespace passed. Generated static outputs ignored. No application or production-config changes in closure; Phase 5.3 isolated runtime and Phase 5.2 proxy evidence remain relevant. Original complete-schema DB fingerprint matches fresh Phase 5.6 baseline, 39/39 tables and 507/507 media; 8 categories, 0 children, 39 published, 6 archived, 45 total, 0 selling-enabled, #305 archived, 16 historical merchant bindings blank, no new/pending migrations. All records preserved. No new dependencies. No Docker build, migrations, live provider requests or original database writes during closure.

| ID | Acceptance criterion | Result / evidence |
|---|---|---|
| A01 | Repository and baseline | PASS — exact root, origin, branch and HEAD |
| A02 | Owner-local browser evidence | PASS — 81 in 135.09s, unchanged app |
| A03 | Phase 5 implementation inventory | PASS — actual path/evidence table |
| A04 | Kavenegar integration reviewed | PASS — simulated acceptance, security, configuration |
| A05 | Zarinpal integration reviewed | PASS — simulated request/verify/reconciliation |
| A06 | Commercial shipping reviewed | PASS — authoritative rates, admin and tests; policy pending |
| A07 | Integrated purchase reviewed | PASS — connected FA/EN and race tests |
| A08 | Financial integrity review | PASS — no confirmed material defect, existing constraints/tests |
| A09 | Commercial security review | PASS — no confirmed critical/high defect in scope; deployment gates remain |
| A10 | Application regression | PASS — 518 |
| A11 | JavaScript regression | PASS — 5 |
| A12 | Lint and formatting | PASS — 195 files |
| A13 | Django checks and migration consistency | PASS — zero issues/no changes/no pending migrations |
| A14 | Production asset build | PASS — Tailwind 4.3.5 |
| A15 | Existing catalog preserved | PASS — full fingerprints |
| A16 | Documentation consolidated | PASS — closure, roadmap, runbook |
| A17 | Live limitations documented | PASS — real provider verification pending |
| A18 | Mandatory Phase 7 gates | PASS — 7.1–7.8, live criteria |
| A19 | Remaining roadmap reconciled | PASS — current 0–8 and historical numbering distinguished |
| A20 | Git commit preparation | PASS — exact manifest, scoped commands, empty index |

**20/20 technical closure criteria PASS.** This does not accept live-provider or production commercial operation. Existing Phase 5.5 deployment operational block remains for Phase 7, not a Phase 5.6 technical failure. Phase 6 awaits separate authorization after owner Git decision.

Final cumulative inventory: 28 modified, 11 new, no deletions, 39 intended files. Phase 5.6 changes only this document plus `docs/development-roadmap.md` and `docs/deployment-runbook.md`. All prior 37 implementation paths listed above retained. Four stage-d7/d8/d9/d10 audit outputs remain untracked and excluded. Credential-signature scan no real secrets found; only existing placeholder matched in `.env.example`, synthetic identifiers/values in tests and documented runtime probes. No actual .env, dumps, backup archives, media, caches, virtual environment, node_modules, generated static assets or local artifacts in manifest; ignore checks passed. Exact sorted unique owner-local staging manifest `/tmp/awim-phase-5-commit-paths.txt`, mode 600, 39 paths, Git index empty. No staging, commit, push or merge performed.

Proposed commit: `Implement AWIM commercial integrations and verify purchase workflows`. After explicit owner authorization, verify branch/head and manifest paths, then `git add --pathspec-from-file=/tmp/awim-phase-5-commit-paths.txt`, `git diff --cached --name-only | LC_ALL=C sort | diff -u /tmp/awim-phase-5-commit-paths.txt -`, `git diff --cached --check`, `git diff --cached --stat`, `git commit -m "Implement AWIM commercial integrations and verify purchase workflows"`. Verify `git status --short` and `git log -1 --oneline` afterward. No unrestricted staging. Preserve historical audit files. Recommended classification: **PHASE 5.6 — TECHNICALLY ACCEPTED, OWNER COMMIT APPROVAL PENDING**.

### Owner final commit authorization and catalog discrepancy (2026-12-21)

Owner formally accepted the Phase 5.6 technical closure (604 complete-suite passes, 20/20 criteria, no confirmed critical/high defect) and authorized local commit only. All production/live acceptance gates remain pending. The 40 published/5 archived expectation originated before the Phase 3.3 final read-only audit. The historical [Phase 3.3 preservation record](phase-3.3.md) explicitly identifies Gifts product #305 as archived, last update 2026-12-18 15:57:54 Tehran before the verified pre-migration backup of 16:29 Tehran; the owner confirmed it should remain archived. The precise motivation for the original archive action is not recorded, but the approved archived state and timing establish the count discrepancy. A read-only check on green_jewelry cluster 7714222304223326245 confirmed #305 still archived and selling disabled, 39 published/6 archived/45 total/0 selling-enabled, and the complete 39-table/507-file fingerprint matches Phase 5.6 starting reference exactly. No catalog changes or Phase 6 work performed. Retain the approved catalog exception and account for four public Gifts products in later commercial catalog preparation. This documentation addition is within the existing 39-file manifest, not an additional implementation path. No regression rerun required for unchanged application code.
