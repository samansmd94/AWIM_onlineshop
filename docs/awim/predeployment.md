# Final pre-deployment engineering record

2026-12-24 UTC. Open pending security disposition, owner acceptance and subsequent publication. Starting feature/v2-motion-marketplace at 1df3e54276bc662d8bc46af442613463ad9e021f. Scoped demo checkpoint 9f1cb4123d07d91b7c8f6acde8c070c8a8d21a23. See [owner session](demo.md), [future gates](deployment-checklist.md) and [technical audit](phase-8-execution.md). Do not deploy from this record.

## Functional audit

|Area|Local evidence and limits|
|---|---|
|Persian and English storefront, responsive navigation, departments, search, filters, details, variants, wishlist and comparison|Existing browser suite and synthetic purchases. Broad search remains a measured limitation.|
|Cart, authentication, profiles, addresses, shipping and checkout|Existing customer and order forms run unchanged. Local console issues fresh one-time codes, with existing expiry, replay and rate controls. Use only a trusted workstation.|
|Initiation, verification, confirmations, history, reservations and inventory|Existing owner-bound payments/mock interface provides reference, server amount and outcomes. Verification still uses MockReceipt and the existing verification service. Test receipts stay outside real settlement and production reporting. No financial inputs or shared OTP.|
|Product lifecycle, media, inventory, pricing, CSV, fulfillment, cancellation, after-sales, reporting and store configuration|Phase 6 evidence retained, current regression passed. Returns and refunds record decisions only. CSV has a 500-row superuser boundary.|
|SEO and Torob|Standard storefront IRR markup, Toman discovery, signed local contract, cursor checks, private diagnostics. No external URL registration. Hosted obligations in [contract](torob-integration.md).|
|Release|Existing Gunicorn, Nginx, private DB, separate migration and application roles, health, static/media, monitoring and recovery package retained. Lockfiles unchanged. Earlier restore runs 25.308 and 26.151 seconds and rollback are historical. Hosted recovery objectives remain open.|

## Demonstration evidence

Separate PostgreSQL 17 random loopback port, private directory and independent Django settings outside the release Dockerfile. No .env import. Only debug loopback, SMS console, mock payment and local Torob. Production rejects console and mock modes. Initialization refuses existing slots. Stop by container ID after label check. For first run use bash scripts/demo/run init final. Use the guide for restart. No private customer data copied. A preliminary slot one identified the missing seed jewelry department. Fixed in final by creating the eighth root before generating 16 products, 24 offers and synthetic image cards.

Chrome walkthroughs on 127.0.0.1:8766 against final slot with isolated subprocess console code capture in memory. Temporary scripts walk.py, negative.py and variable.py used uv run --locked python with Playwright, Chrome, fresh browser contexts per language, 1280px Persian and 390px English. Requested home, search and product URLs directly, then used real forms through cart, OTP, new profile, address, delivery, confirmation, mock gateway and order history. Simple 101 verified orders 1 and 2 at 260000 Toman. Failed attempt 3 and cancelled attempt 4 left orders pending. Blue variant 100 verified orders 5 and 6 at 285000 Toman. All six returned to order detail and history responded 200. Four sale movements and two units deducted on each successful SKU. Authenticated Django client checked discovery, operations and first order and payment administration (200 each) inside rolled-back fixture transaction. Full manual navigation and visual review remain with owner. No captured passwords or OTPs in Git.

## Current preservation reference

Git history search, migration_fingerprint implementation, earlier Phase 4/5 field exclusions and Phase 6–8 records did not recover the precise historical serialization or a prior per-file manifest. No identified record-level unauthorized change. Matching counts cannot settle historical equivalence. Prior aggregates 2fe439c8570b83268e23c6797375265bc3028e2820ce7572f9bf9922f5b20230 and 99f5b5832cbcb0a4d7bbbee498b420e90bb3b293fe1aa536c2157f6bdf9f477e remain unverified. Keep both. Current d3d95b845d51ad234592cdba89588c6a345882fd303cfec87025e9fc88f8bcc1 and 9624016b3bb118bc88121276a029aedecaa82b76a268278256a3f5d217e6464d exactly match the last checkpoint. Sorted primary keys, DjangoJSONEncoder with sorted keys, native timestamp encoding and UTF-8, relative sorted media names and per-file digests are defined by the committed helper. Standalone private reference stored at ~/.local/share/awim-verification/reference-1df3e54.json. Repeated comparison matched all 39 groups and 507 file hashes. All four previous audit SHA-1 values matched. Counts and products 303 and 305 match the previous record. Recheck with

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
from pathlib import Path
assert c.connection is not None
files={str(p.relative_to("media")):hashlib.sha256(p.read_bytes()).hexdigest() for p in sorted(Path("media").rglob("*")) if p.is_file()}
assert json.loads((Path.home()/".local/share/awim-verification/reference-1df3e54.json").read_text()) == dict(reference=f,files=files)'
```

## Verification

PostgreSQL 588 in 81.65s, Chrome 90 in 160.23s, JavaScript 5 in 46.094208ms. Zero failures, skips or deselections. 683 executions vs historical 682. Added cursor traversal coverage. Torob, production settings, commercial and isolation cases included. Walkthroughs counted separately. In two fresh shells use the following preamble once per suite and run one of the two test commands each time

```sh
set -eo pipefail
d=$(mktemp -d)
export POSTGRES_PASSWORD=$(openssl rand -hex 32) POSTGRES_USER=postgres POSTGRES_DB=awimverify POSTGRES_HOST=127.0.0.1
cid=$(docker run --rm -d -e POSTGRES_PASSWORD -e POSTGRES_DB -p 127.0.0.1::5432 postgres:17)
trap 'docker stop "$cid" >/dev/null' EXIT
export POSTGRES_PORT=$(docker port "$cid" 5432/tcp|cut -d: -f2)
test -n "$POSTGRES_PORT"
until docker exec "$cid" pg_isready -U postgres -h 127.0.0.1 >/dev/null; do sleep 1; done
printf '%s\n' 'from config.settings.testing import *' 'from pathlib import Path' 'MEDIA_ROOT=Path(__file__).parent / "media"' > "$d/isolated_settings.py"
export PYTHONPATH="$d:$PWD" DJANGO_SETTINGS_MODULE=isolated_settings

time caffeinate -i uv run --locked pytest -q --ignore=tests/browser --tb=short
time caffeinate -i uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
```

In a fresh development shell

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
npm run build
node --test tests/*.cjs
```

Checks passed, 252 Python files formatted. After a shell wrapper error the standalone production manage.py check --deploy ran successfully with W004 (hosted HSTS outstanding). No schema changes. [Provider record](phase-7ae-verification.md) retained. Official Zarinpal Python SDK advertises sandbox capability. The online sandbox guide remained inaccessible. No verified current environment, merchant-free access, non-financial conditions, currency constraints or localhost callback approval. No external sandbox call. Keep live providers disabled.

## Release security

Original exact images and package list in [Phase 8 evidence](phase-8-execution.md) and [findings](phase-8a-findings.md). Updated Grype cache reported latest v6.1.11 built 2026-12-24T06:22:58Z. Fresh offline Grype 0.124.0 totals 213/481/472 reproduced. Offline tool version lookup warnings are separate from vulnerability data. Pillow through 13.0.0 remains affected with no patch listed by [GitHub](https://github.com/advisories/GHSA-rr9w-vmjp-9cg9). Prior ImageMath assessment remains applicable.

Debian [shadow](https://security-tracker.debian.org/tracker/CVE-2026-150246) and [glibc](https://security-tracker.debian.org/tracker/CVE-2026-84243) security builds confirm backports. [libxml2](https://security-tracker.debian.org/tracker/CVE-2026-6653) still listed vulnerable on trixie with minor issue classification. Do not equate that rating with clearance. Bulk tracker JSON download timed out and was excluded. Preserve existing critical and high reviews and require individual distribution review of unresolved cases before deployment. No major version, existing tag or runtime deployment changes. Separate candidate rebuilds limited to packages with reported high fixes.

```sh
d=$(mktemp -d)
for img in awim-local:8a postgres:17 nginx:stable; do
 n=${img%:*}
 packages=$(awk -F'|' -v n="$n" '$1==n&&$2=="High"&&$6!="-" {print $4}' docs/awim/phase-8a-findings.md|sort -u | xargs)
 user=$(docker inspect -f '{{.Config.User}}' "$img")
 printf 'FROM %s\nUSER root\nRUN apt-get -o Acquire::Retries=0 -o Acquire::http::Timeout=15 -o APT::Update::Error-Mode=any update && DEBIAN_FRONTEND=noninteractive apt-get install -y --only-upgrade %s && rm -rf /var/lib/apt/lists/*\nUSER %s\n' "$img" "$packages" "${user:-root}" |docker build -t "awim-candidate:$n" - > "$d/$n.build" 2>&1 || { tail -2 "$d/$n.build"; continue; }
 docker image inspect "awim-candidate:$n" --format '{{.Id}}'
 docker save "awim-candidate:$n" > "$d/candidate.tar" && docker run --rm --network none -v awim8grype3:/.cache -v "$d/candidate.tar:/input.tar:ro" -e GRYPE_DB_AUTO_UPDATE=false anchore/grype:latest docker-archive:/input.tar -o json > "$d/$n.candidate.json"
done
```

|Local candidate image ID (sha256)|Critical|High|Medium|Low|Negligible|Unknown|
|---|---:|---:|---:|---:|---:|---:|
|awim-local 773a8311d43a04784fdf6e25c6fd6d506dbc43615b2b2525f263f4468467c393|2|64|76|13|54|0|
|postgres 4028b74c08d6508adcad26c0d1c3ff382a2c402e04aafbca002ddafe6e36f756|9|108|132|35|118|4|
|nginx ceac4a2accd30e72ba5f733a5b2080c28cdfb3475abe8d4b6b8b8ce41806f9de|20|158|132|16|119|7|

No critical or high candidate matches had a scanner-supplied fix. No sign-off. Prioritize libc and libssl as runtime dependencies. Inspect DB XML, SASL and Kerberos feature use and Nginx linked modules. No established AWIM path for Perl Module::Load, curl credential processing or TIFF parsing. Do not remove essential Debian packages or change distribution or PostgreSQL major version merely to change counts. Full distribution applicability analysis remains incomplete. The candidates are isolated, unpromoted and require review before use. Scanner reports remain outside Git. Compose awimrelease1df3 with these three image overrides, independent volumes and private temporary configuration passed startup and migrations. Proxy health still starting at sampling, HTTPS readiness returned ok. Fixture script confirmed paid and pending, then project stopped. No recovery changes or fresh restore claim.

## Continuation

Public GitHub origin samansmd94/AWIM_onlineshop had only main at 730d7d174b148bf0b322b9af7edc6410efacf35d, an ancestor of the local branch. Gitleaks redacted history review of initial 45 commits reported zero leaks. Recheck all outgoing commits including final changes, private data, large files and remote refs immediately before publication. No push until security resolution and owner acceptance. Current head of this document is discoverable via git log -1 --format=%H -- docs/awim/predeployment.md. Next reconcile candidate package advisories against distribution and upstream notices, document review and test accepted image pins, obtain owner results and commit closure only if gates pass. Then use git push origin HEAD:refs/heads/feature/v2-motion-marketplace and verify git ls-remote origin refs/heads/feature/v2-motion-marketplace equals git rev-parse HEAD. Stop on divergence or sensitive history.

## Targeted AWIMShop source release

Start 63356a4868675747f9e0b328143e36b8ef3deda1 on feature/v2-motion-marketplace. [Focused owner review](demo.md#focused-release-review-supersedes-the-longer-checklist-for-final-acceptance). No publication until acceptance and closure checks. No external provider activation.

### Payment recovery

Order row locking and the blocking-attempt uniqueness constraint already prevented duplicate initiation. The initiation timeout persists unknown. An interrupted worker can also leave requesting. Without authority both outcomes now block customer initiation and cancellation controls. A direct repeat returns to detail. Active inventory remains held beyond expiry in availability, stock adjustment and admin checks. Cancellation is refused and expiry skips the order. The customer should contact support with the order number. Do not retry on elapsed time.

Locate the order desk via operations, capture the case using an internal note, record provider, environment, request UUID, order reference and amount and escalate through an authorized operator. Never record secrets. The existing reconcile_payment command supports authoritative verification only with a saved authority. There is no confirmed Zarinpal recovery by request UUID. Leave an unresolved real attempt blocked until official evidence and an approved resolution are available. Do not write authority, fabricate rejection, or use a callback status as evidence. Confirmed provider rejection or authoritative failure/cancellation permits ordinary retry while the order and stock reservation remain valid. Mock-only recovery under existing staff permissions and confirmation restores the original UUID authority to the same attempt, with operational event in one transaction. This cannot resolve real payments.

Verification claims a negative bigint advisory key per attempt before provider transport. Concurrent waiters reload the persisted result without contacting the gateway. Normal calls use a dedicated session lock on the request connection with finally cleanup and no row locks during transport. Existing outer transactions use transaction locks until commit. PostgreSQL disconnect or rollback of a transaction claim releases ownership. Retain direct sessions, bounded transport timeout and database connection health checks. If a worker becomes unresponsive investigate it before retry. A later unknown with authority can be verified again. Existing finalization locks and validates order, merchant, amount, reference and inventory. No network request can be made exactly once across an arbitrary process or network failure. Keep authoritative reconciliation.

### Development migration

Verified original cluster 7714222304223326245, one inspection connection only, no active writers. Private pre-switch directory ~/.local/share/awim-verification/pre-awimshop-63356a4 includes original local environment, globals and custom dump (SHA256 20d6d4fe349972c4241e92bcd4953b28c93a92297d7fd7a06ff14fd478b5a5fe). Parsed with pg_restore before switch. Further isolated network-disabled restore confirmed 44 products, 17 orders and 62 pre-switch migrations. Stopped the original container, copied its cold volume with cp -a from a read-only mount into an empty labeled volume, compared recursively with diff -qr, then used ALTER DATABASE and ALTER ROLE on the isolated copy. SCRAM credentials and ownership retained. Temporary local rename role removed. Verified the new instance before changing the local environment. Project, database and owner awimshop, container awimshop-db-1, volume awimshop_postgres_data. Rollback instructions in the runbook. Old volume and rehearsal resources retained.

Order migration 0006 assigns GJ to existing rows then uses AWIM for new records. Confirmed GJ on 17 development and six final demo orders. New generated SKUs use AWIM, existing and retired codes remain unchanged. Preserve historic migrations, release socket /run/gj for existing proxy compatibility, SQL trigger names and green_jewelry.allow_test_review_payments referenced by installed triggers, legacy Stage 3 harness, historical benchmark guards, old order search and audit format. Renamed session cookies and context require sign-in again.

Before and after, private reference comparison matched all 39 groups and 507 files. Repeat the earlier reference command adding reference_prefix to exclude_fields alongside alt_en after migration. No earlier evidence replaced. D7–D10 audit hashes unchanged. Confirmed eight active roots, 44 parents (39 published, five archived, zero draft or sellable), 27 variants, 45 image rows, 17 orders, 18 items, 16 attempts, 18 reservations, 41 history rows, 303 published disabled preview and 305 absent.

### Release checks

Same disposable PostgreSQL preamble and commands as above. Initial targeted run had six failures due to a malformed template delimiter. Corrected and reran the following once successfully, 64 passed in 18.07 seconds

```sh
uv run --locked pytest -q tests/test_payments.py tests/test_zarinpal_production.py tests/test_commercial_purchase.py tests/test_operations.py tests/browser/test_controlled.py::test_uncertain_initiation tests/browser/test_controlled.py::test_phase7_mock_payment --browser-channel chrome --tb=short
```

Consolidated non-browser 589 passed, one failed in 93.79s. Historic rollback test queried reference_prefix on the pre-column schema. Updated the test projection and asserted new AWIM and migrated GJ references separately. uv run --locked pytest -q tests/test_reviews.py::test_i18n_metadata_upgrade_preserves_historical_records --tb=short passed 1 in 6.35s. No runtime change or second full run. Node 5 passed in 46.38ms. Django checks, migration and lock consistency, Ruff lint and formatting, Tailwind build, msgfmt comparison and whitespace checks passed. Separate paymentcheck demo slot browser walkthroughs confirmed one paid AWIM reference plus two pending unknown attempts without authority, English and Persian messages, reload without payment form. Final demo slot preserved. Development home 200. No live operations.

Chrome 91 passed in 171.13s. Across distinct final cases 590 PostgreSQL including the corrected test rerun, 91 Chrome and 5 Node give 686, with no remaining known failures, skips or deselections. The 64 targeted passes overlap. Isolated admin confirmation recovered the original simulator authority and recorded one check event in a rolled-back verification transaction.

Final release targets built with the commands in the runbook. Scanned local archives using Grype 0.124.0, existing valid 2026-12-24T06:22:58Z v6.1.11 database, networking and automatic updates disabled. Critical/high counts by sha256 image ID

- app aa97390e98b6915fb667ea66438c350d77a25cd3bf15b5c754a837af4537b3bf 2/64
- database 169a0e235c99770c66e5079a17224713b8fca3f5624220084d869859c46c3211 9/108
- proxy 8eb14c64d3f9dbe6801892e74b93b24c2ec9053089fa12c6ebddc9c32c8c7767 20/158

These match the previous remediated counts with no further scanner-reported critical/high fixes. Keep prior package family review, Pillow monitoring and direct-media restrictions. Check enabled modules, transitive runtime use and current vendor advisories before promotion. Source publication does not waive 31 critical and 330 high package matches or hosted security review. No provider, hosting or domain activation.

Fresh Compose project awimshop63356 with the three reviewed images passed migrations, all three health checks, HTTPS readiness and simulated paid/pending fixtures. Stopped the isolated stack. After the six owner checks, review any corrections, record acceptance in a separate closure commit, repeat redacted history scan and remote checks, then git push -u origin feature/v2-motion-marketplace and verify the full remote hash. No earlier push.

## Final owner acceptance — 2026-12-24

The owner completed all six focused release acceptance checks.

| Acceptance requirement | Result |
|---|---|
| AWIMShop development startup | PASS |
| Demonstration purchase | PASS |
| Unknown payment recovery | PASS |
| Administrative verification | PASS |
| Torob readiness and isolation | PASS |
| Preservation and security review | PASS |

Final owner acceptance: 6/6 PASS.

Implementation checkpoint:
6c0caa78b113b74c64b9ada771e3ac2f85c36218

### Final verification summary

- 590 successful PostgreSQL cases, including one corrected test rerun.
- 91 successful Chrome browser cases.
- 5 successful JavaScript cases.
- 686 distinct successful regression cases.
- No remaining known regression failures.
- Payment initiation uncertainty and concurrent verification protections accepted.
- AWIMShop database and infrastructure migration accepted.
- Pre-acceptance preservation reference matched 39 business groups and 507 media files.
- Development product edits were observed during subsequent owner testing; historical fingerprint equivalence is not asserted for those later changes.
- Unnecessary rehearsal containers removed without volume deletion.
- Normal development requires one PostgreSQL container.
- Independent demonstration environment retained.
- Original database rollback volume retained.

### Source release scope

The owner accepts the pre-deployment source release and authorizes
publication to the existing GitHub development branch.

This acceptance does not constitute hosted production security clearance.

Remaining deployment requirements:

- Review outstanding container vulnerability applicability.
- Resolve 31 critical and 330 high scanner package matches as appropriate.
- Verify official Zarinpal sandbox and live provider requirements.
- Activate Kavenegar, Zarinpal and Torob through authorized accounts.
- Configure hosting, domains, HTTPS, backups and monitoring.
- Prepare the commercial catalog before public launch.

No live commercial operations or public deployment were performed.

The release is owner accepted. GitHub publication remains subject to
final outgoing-history checks and successful remote verification.

## Release candidate 2 verification

The cart renders its native quantity field and Update submit button before
enhancement. Step buttons start disabled because their actions depend on
the delegated handler. Initial load and cart replacement enable them when
ready, before restoring focus. The browser suite exercises normal loading,
a held storefront script, a failed removal and a successful retry.

Verify runs on pushes including tags. It uses Node 24 actions, GNU gettext,
the tracked cleanup fixture and Playwright Chromium. Require a successful
run for the exact release commit and check the tag run before publication.
The temporary Pillow exception remains scoped to the advisory in
[the deployment checklist](deployment-checklist.md). Hosted security
clearance and external provider activation remain separate gates.
