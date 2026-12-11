# Phase 9 Stage 3 — Step 110 verification and deployment preparation

**Step 112 closure:** Stage 2 and Stage 3 accepted. Prior blocked/pending statements below are historical; owner completed 52/52 Chrome tests, 23/23 manual checks and isolated production rehearsal. See [final acceptance](final-acceptance.md) for current status and evidence.

Stage 2 accepted at main a0c627d, 32 unstaged candidates. Stage 3 work is
uncommitted. See phase-9-stage-2.md for historical evidence: 347 backend and
52 owner browser baseline; Stage 2 28 targeted, 7 trigger parity, recovered
5,000-product benchmark. These are not new Stage 3 results.

## Historical Step 110 verification status (superseded by Step 110.2)
PostgreSQL refused 127.0.0.1:5432 connections. Docker daemon socket missing:
unix:///Users/saman/.docker/run/docker.sock. Foundation probe returned 1
passed and 4 setup errors, no application assertion failures. Do not use SQLite.
Fresh migration, full 373-test backend regression, concurrency, extended
performance and browser runtime verification remain blocked. Previous 100,
1,000 and 5,000 product benchmark is preserved and not repeated.
Managed browser previously SIGABRT/EPERM; do not repeat blocked launch.
Physical keyboard/select, screen reader, reduced motion, full responsive
matrix, no-JS and repeated gallery replacement remain owner-local checks.
No field CWV or WCAG certification claim.

## Work prepared
Separate production-like Compose, Dockerfiles, hash-pinned deployment-only
Gunicorn requirements, Nginx HTTPS loopback config, private Unix socket and
database network, explicit trusted-proxy opt-in, static/media roots, non-root
application, minimal health checks, CI verification workflow (not executed on
GitHub), operational/deployment runbook. Default HSTS and indexing off;
external payment and SMS remain disabled. No migration, no modified existing
lockfile. Stable live region around review fragment improves announcements;
actual assistive technology behavior is unverified. Existing review filter
browser test remains in consolidated suite. No separate acceptance cycle.

## Historical Step 110 dependency blocker (Django update resolved)
Official Django release 5.2.20 (2026-12-02) supersedes locked 5.2.19 and fixes
seven security issues including two high severity. See
https://www.djangoproject.com/weblog/2026/dec/02/security-releases/ .
Attempted live lock refresh timed out against PyPI psycopg metadata.
Do not publish this image as a release until upgrade and full regression.
Owner-local: uv lock --upgrade-package 'django==5.2.20' then uv sync --locked.
Review resulting diff and rerun all checks. npm audit failed before TLS to
registry.npmjs.org; pip-audit unavailable in offline cache. No clean audit claim.
Gunicorn 27.0.1 and packaging 26.4 wheel hashes pinned independently of app
lock; Gunicorn PyPI release metadata https://pypi.org/project/gunicorn/27.0.1/ .
Actual runtime dependency install/build not verified. CI includes audits;
no automatic deploy.

## Historical Step 110 local verification procedure
See final report for actual command results. Owner-local after PostgreSQL
service available, use fresh test DB through pytest-django (never migrate
original DB). Set POSTGRES_DB to a unique synthetic name, e.g.
gj_stage3_verify_20261210, with existing local test-role credentials. Verify
test DB name does not collide with existing databases before running.
```sh
uv run --locked pytest -q tests --ignore=tests/browser --tb=short
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
```
Expected collections 373 backend and 52 browser after final source changes.
Fresh migration is part of default pytest-django creation; no --reuse-db.
Run deployment rehearsal in docs/deployment-runbook.md. Manual: at widths
320/375/390/768/1024/1280/1440/1920 inspect representative storefront, gallery,
search, cart, checkout, payment, account, review and error states. Test keyboard
and focus restoration, native province/city selects, keyboard-only checkout,
screen reader form errors and asynchronous review announcements, text zoom/reflow,
reduced motion and complete no-JS flows. In review section test rapid rating
changes, page reset, filtered paging, correct statistics, scroll/gallery/variant
preservation and fallback button. Test repeated HTMX gallery replacements.
Firefox/WebKit and browser laboratory CWV only if available; no compatibility
claim before execution. Stage 4 not started; commercial activation prohibited.

## Historical Step 110 accessible checks
Python invocations used UV_CACHE_DIR=/tmp/gj110-uv and uv run --locked
--offline --no-sync (existing installed environment). Final selection excluding
database-dependent tests by marker and fixture dependency: 76 passed,
297 deselected in 0.36s; total 373 collected in 0.05s. The four new health/proxy
tests passed in 0.04s (overlaps 76). Browser collection: 52 in 0.02s.
Ruff check passed; format check 153 files. Tailwind build passed (45ms compiler).
Node tests 2 passed, 51ms. Django development checks zero issues.
Migration model consistency no changes detected, but DB history check warned
because PostgreSQL unavailable. Production deploy check retained W004.
uv lock --offline --check resolved 22 packages, no changes; npm ls --all
and root dependency declaration consistency passed. npm clean install not
verified. Compose config --quiet passed using synthetic values and /dev/null
env-file; no runtime/image build. git diff --check passed. Final status:
24 modified tracked and 20 new untracked files, 44 candidates, zero staged,
HEAD a0c627d, no deletion, no original DB/media/backup operation.

## Step 110.2 — resumed verification (2026-12-10)

Owner reported Docker Engine 29.8.0, Compose 5.5.1 and original PostgreSQL
17 container restored with volume preserved; owner upgraded Django to 5.2.20
with locked sync. Managed verification confirmed installed 5.2.20, uv lock
--offline --check (22 packages) and a lock diff limited to Django version and
distribution metadata; no repeat update. Official upstream December 2 security
advisory confirmed corrected release. Gunicorn 27.0.1 and packaging 26.4 wheel
SHA-256 pins match published PyPI metadata. No package wheel install was
performed; Gunicorn package has no published provenance attestations. Python
audit attempted again: PyPI pip-audit metadata timed out. npm audit failed
before TLS to registry.npmjs.org. No clean audit claim; audit still required.

Managed PostgreSQL connection succeeded (17.12). Read-only existence check
confirmed isolated names gj_stage3_verify_1102 and test_gj_stage3_verify_1102
absent before testing. pytest-django created fresh isolated test databases,
not original DB; no reuse. Explicit migration check verified current_database
test_gj_stage3_verify_1102, 46 public tables, 42 applied migrations, consistent
history and empty migration plan. Full backend regression 374 passed in 22.84s
(includes new variable-product SEO test: targeted discount, IRR conversion,
in/out of stock, approved aggregate rating and filtered noindex). Dedicated
selection plus explicit migration check: 42 passed, 333 deselected in 4.58s
(41 overlapping concurrency/race tests and one temporary migration probe).
Targeted Stage 3 selection 5 passed in 0.80s overlaps full regression.
No failures. Browser collection 52 in 0.02s; runtime still owner-local due to
known managed Chrome launch restrictions. No new migrations.

Commands used UV_CACHE_DIR=/tmp/gj110-uv and uv run --locked --offline --no-sync:
- POSTGRES_DB=gj_stage3_verify_1102 pytest -q tests --ignore=tests/browser --tb=short
- same isolated DB pytest -q -s -c pyproject.toml /tmp/gj1102_migration.py tests
  --ignore=tests/browser -k 'fresh_isolated_migration or concurrent or concurrency or race'
  --tb=short
- same isolated DB pytest -q -s -c pyproject.toml /tmp/gj1102_perf.py
- python manage.py check --settings=config.settings.development: zero issues
- python manage.py makemigrations --check --dry-run --settings=config.settings.testing:
  no changes detected, no DB warning
- production check --deploy using synthetic secrets: one intentional W004
- pytest --collect-only -q tests/browser --browser chromium --browser-channel chrome
- ruff check . and ruff format --check .: passed; 154 files after benchmark saved
- node --test tests/*.test.cjs: 2 passed, 59ms
- npm run build: passed, 50ms compiler
- git diff --check: passed
- isolated Docker Compose config --quiet with synthetic environment and /dev/null
  env-file: passed; Docker API remains permission denied at
  unix:///Users/saman/.docker/run/docker.sock despite owner daemon running.
  No build, containers, proxy TLS, cookie, static/media runtime or recovery
  rehearsal performed. Use deployment-runbook.md owner-local.

### Extended isolated performance
Benchmark 1 passed in 8.11s. 200 variable products, 600 variants, 200 discounts
(100 fixed, 100 percent), 100 active reservations created through checkout,
101 approved verified-purchase reviews, 201 synthetic orders. Authenticated
customer and staff sessions. Warm-up plus 3 measured requests per endpoint.
Median [min–max] milliseconds, queries and card count:

| Endpoint | Median [range] | Queries | Cards |
|---|---:|---:|---:|
| Rated available listing | 51.59 [50.61–52.18] | 14 | 20 |
| Page 10 sorted price | 29.90 [28.32–30.27] | 14 | 20 |
| Product detail | 35.42 [34.93–36.00] | 29 | 4 related |
| Cart | 10.44 [10.42–13.44] | 16 | 0 |
| Checkout review | 11.23 [10.78–14.32] | 21 | 0 |
| Order history | 5.29 [5.01–5.36] | 7 | 0 |
| Review history | 13.87 [13.52–17.20] | 11 | 0 |
| Admin order listing | 25.54 [25.38–26.55] | 5 | 0 |

Eight guest listing GETs across four threads: median 88.36ms, range
80.36–98.37ms, all HTTP 200. Not a production load/capacity test.
EXPLAIN ANALYZE high-offset discounted available sorted query: 0.634ms
planning, 27.536ms execution, 20 returned rows; quicksort 76KB, reservation
index scans, correlated price/discount subplans. No new indexes justified.
Previous Stage 2 simple catalog benchmark retained, not repeated. Benchmark
source archived as scripts/verification/stage3_performance.py (explicit opt-in,
guarded isolated DB prefix, formatted after measured execution). Browser
lab/field CWV remains unverified.

### Remaining owner-local operations only
1. Run dependency audits (runtime export and separate deployment requirements,
   npm audit) on a network with registry access; resolve genuine findings.
2. Run 52 collected browser cases on local Chrome using unique isolated
   POSTGRES_DB; manual accessibility checklist above. No separate review-filter gate.
3. Run isolated production rehearsal documented in deployment-runbook.md.
   No original data/volume, no commercial activation.
No need to restart development DB or repeat Django update or backend
regression unless subsequent changes invalidate results. Final owner acceptance
and Git checkpoint remain separate. Stage 4 has not started.

Final candidates: 25 modified tracked, 21 new untracked, 46 total, zero
staged, HEAD a0c627d; no unexpected deletions, no new application migration,
only authorized Django lock change. Original DB read-only inspection only;
test mutations were isolated; media-writing tests use temporary storage.
No exhaustive new fingerprint comparison or restoration rehearsal.

## Step 111B — dependency closure and final compatibility regression (2026-12-11)
Owner evidence accepted: Docker Engine 29.8.0, Compose 5.5.1, PostgreSQL 17
restored on port 5432 with existing volume preserved. Owner resolved Django
5.2.20 and Pillow 13.0.0, 22 locked packages, installed via uv sync --locked.
Owner reported 42 known vulnerabilities against previous Pillow 12.3.0;
updated runtime Python audit and deployment Gunicorn audit reported none,
npm audit reported zero vulnerabilities. These are owner-executed results,
not an independent comprehensive security certification; no audit repeated
because resolved packages did not change. Managed checks independently
confirmed versions and exact lock diff: Django and Pillow only, no removed
packages. Django minimum tightened to >=5.2.20,<5.3, Pillow >=13.0.0,<14.
Offline resolver lacked cached metadata for Django. Since existing pin already
satisfied the new specifier, synchronized only the corresponding uv.lock
requirement metadata; uv lock --offline --check passed (22 packages).
Runtime export passed and Linux CPython 3.14 Pillow wheels for ARM64/x86-64
are recorded in lock. Actual image build remains unverified.

Pillow 13 official notes reviewed:
https://pillow.readthedocs.io/en/stable/releasenotes/13.0.0.html .
Dropped Python 3.10, removed I-mode PNG implicit conversion, dtype-changing
fromarray mode override, legacy child-image/show/CMS/EXIF APIs do not affect
our code, which runs Python 3.14 and normalizes to RGB/RGBA before WebP save.
Reviewed optimized_image, ImageForm and previews, variation images,
demo illustration and all PIL imports. No compatibility source correction
needed. Ten new synthetic in-memory cases cover JPEG/PNG/WebP, alpha and
palette transparency, grayscale/CMYK conversion, EXIF rotation and resize,
corruption, animation, edge and decompression-bomb limits, demo generation.
All passed (2.36s). Existing upload byte/pixel limits, image verification,
allowed formats and rejection behavior unchanged. No original media touched.

Final full PostgreSQL regression after dependency update: 384 passed in
23.51s (374 previous + 10 focused Pillow cases). Unique database names absent
before execution; tests used POSTGRES_DB=gj_stage3_111b, fresh
test_gj_stage3_111b. Dedicated migration/concurrency check verified 46 tables,
42 applied migrations, no pending plan, consistent history. Dedicated selection
42 passed in 4.85s (41 overlapping concurrency/race cases + 1 explicit migration
probe; 343 deselected). No new migrations.
Browser collection 52 in 0.02s, actual runtime remains owner-local.
Managed Docker socket permission denied despite owner daemon running; no
repeat attempt. Compose config --quiet passed. Django development check zero
issues, makemigrations --check --dry-run no changes, deployment check W004
intentional. Ruff lint and formatting 155 files passed, JS 2 passed in 65ms,
Tailwind build passed 51ms, npm root declarations/tree and uv lock passed,
git diff --check passed.

Extended benchmark rerun with updated dependency set and archived script:
200 variable products/600 variants, 200 discounts, 100 reservations,
101 approved reviews and 201 synthetic orders. Three samples after warm-up.
1 passed in 7.98s. Median [min–max] milliseconds, queries, cards:
| Endpoint | Median [range] | Queries | Cards |
|---|---:|---:|---:|
| Rated listing | 33.94 [33.46–35.47] | 14 | 20 |
| Page 10 | 29.53 [28.74–30.62] | 14 | 20 |
| Detail | 37.26 [36.83–38.59] | 29 | 4 |
| Cart | 11.38 [10.88–14.03] | 16 | 0 |
| Checkout review | 11.32 [11.22–11.35] | 21 | 0 |
| Orders | 5.25 [4.81–5.51] | 7 | 0 |
| Reviews | 14.42 [14.15–14.76] | 11 | 0 |
| Admin orders | 24.64 [24.25–24.92] | 5 | 0 |
Eight GETs across four threads: median 83.69ms [75.32–88.02], all 200.
EXPLAIN ANALYZE planning 1.374ms, execution 14.052ms, 20 rows, quicksort
76KB, reservation index scans. No new index justified; not production
capacity or field CWV. Prior Step 110.2 and Stage 2 measurements preserved.

Historical Step 111B gates (completed by owner before Step 112): 52 controlled browser tests, physical accessibility
checklist (including review filtering), isolated production rehearsal in
deployment-runbook.md, then owner acceptance. No dependency update or audit
repeat required at this snapshot. No Stage 4. Original database read-only
inspection only, test changes isolated; original media/backups untouched
(no exhaustive new fingerprint). Candidate baseline actually 47 (46 from
110.2 plus pyproject.toml modification); final 48 (26 tracked,22 untracked)
including new focused test. Zero staged, main a0c627d. No commit.

## Final owner acceptance (Step 112)

Owner-local Chrome 52/52 in 83.91s, manual 23/23, and isolated production
rehearsal accepted. All 438 unique automated regression tests passed. No
repeat run necessary for documentation-only changes. Commercial gates and
HSTS warning remain; final Git checkpoint awaits owner execution. See
[final acceptance](final-acceptance.md).
