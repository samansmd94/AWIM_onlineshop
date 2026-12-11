# Step 116.6/116.7 — browser regression diagnosis

## Evidence and scope (2026-12-11)

Baseline `main` / `c144d15`; the working tree was clean at initial inspection.
The owner-supplied GitHub Actions report contained 52 collected browser tests,
15 passes and 37 failures in 356.78 seconds. Five were direct OTP scenarios
(request counting, transport-before-server, expired/exhausted challenges twice,
and clipboard/duplicate events); 32 were authentication-dependent downstream
failures. The earlier owner-local Chrome run passed 52 in 83.91 seconds.
The failed CI run did not reach later image-build and audit steps.

The OTP enhancement script was tracked at HEAD, not ignored, and its working
copy initially matched HEAD byte-for-byte. Django's testing static finder locates
it. The isolated testing live server returned HTTP 200 with JavaScript MIME
and exactly the local source bytes. The template uses a deferred script; the
existing generated HTMX/CSS/font assets are prepared by `npm run build` in CI.
There is no demonstrated missing tracked OTP asset.

Two concrete defects were identified: an input entered before deferred script
initialization was silently treated as the previously rejected value, and the
clipboard test used macOS-only `Meta+V`. A Node VM execution of the committed
script with a populated live input and empty initial value produced zero POSTs.
This demonstrates the timing defect, but the old CI report lacks network and
console diagnostics; attribution of every historical CI failure to this defect
remains unconfirmed until the corrected Linux CI run.

## Corrections

- Establish the rejected-value baseline from the server-rendered default rather
  than the live input; register handlers and check the current value once at
  initialization. The existing busy/uncertain guards, normalized five-digit
  validation, CSRF form data, and explicit recovery GET remain intact.
- Bump the OTP script cache version. Preserve manual form submission without JS.
- Use Playwright's platform-neutral `ControlOrMeta+V`. Require actual OTP
  enhancement readiness in the shared JS-enabled login helper; do not impose
  this on the manual no-JS test.
- Add an HTTP static serving regression, deterministic Node regression and a
  browser regression that holds the OTP script response until after input.
- Add CI Git/static finder preflight and failure-captured browser diagnostics
  for static response status, failed static requests, JS exceptions and console
  errors. Do not log bodies, cookies, query strings or console message text.
  No browser channel, timeout, security policy or existing CI gate was changed.

## Verification

Managed execution: original isolated PostgreSQL backend suite 384 passed in
23.55s; newly added static HTTP test 1 passed in 1.07s. Thus 385 distinct backend
cases passed across these two selections. Node JavaScript 3 passed. Ruff lint
and formatting (157 files), Django system checks, Tailwind production build,
Python lock check (22 packages), installed npm dependency listing and Git
whitespace passed. Migration generation reported no changes; the initial check
against a deliberately absent isolated base database warned that it could not
check that database's migration history. The final read-only migration check
with standard local database configuration reported no changes without warnings.
No migrations were changed or applied
to the original development database. Installed Django 5.2.20/Pillow 13.0.0.

Browser collection: 53 tests. Managed Playwright Chromium executable is absent;
one attempt with the established owner-local Chrome channel failed before the
new test body with SIGABRT/EPERM (1 setup error, 52 deselected, 1.61s). The browser
regression is not newly verified. Do not report the prior local browser pass as
evidence for this correction. The previous owner-local dependency audits and
production infrastructure rehearsal remain historical; the CI image-build and
audit gates are retained and must complete on the next CI run. Managed Docker
daemon access was denied at its Unix socket; no image build was performed.
No new registry vulnerability audit was executed in this correction session.

## Owner verification and checkpoint

From the actual repository with existing local PostgreSQL configuration, use a
fresh, uniquely named isolated pytest database (the named base database need
not exist; pytest creates its prefixed test database):

```sh
npm ci
npm run build
node --test tests/*.test.cjs
POSTGRES_DB=gj_ci_verify_1167_owner uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
```

Expected collection is 53; verify all pass. This is the established macOS local
Chrome procedure, not a replacement for the existing Linux CI Chromium gate.
After owner review and a separately authorized Git checkpoint/publication,
require the full GitHub Actions run to pass (including image and audit gates).
If OTP failures persist, inspect sanitized static statuses and JS error markers
before choosing another correction. No production payment/SMS/public indexing
activation or deployment is authorized by this step.

## Step 116.8.1 — owner-local verification and no-JavaScript helper correction

The owner reported npm installation passed, npm audit found zero vulnerabilities,
Tailwind build passed, and JavaScript regression passed 3/3. The owner-local
Chrome browser regression returned 52 passed and 1 failed in 103.38 seconds.
The remaining failure was `test_phase8_review_no_javascript[chromium]`: its
explicitly JavaScript-disabled context called the shared `start` helper without
passing `javascript=False`, so the helper incorrectly required the JavaScript-only
`data-otp-ready` attribute. The helper already supports this explicit opt-out.

The corrected call is `start(page, site, javascript=False)`. The existing
manual OTP fallback and review assertions are unchanged. All shared helper
call sites and six explicitly JavaScript-disabled contexts were inspected; the
manual OTP test already passes the flag, and the other four no-JavaScript
contexts do not use this helper. JavaScript-enabled callers retain readiness
verification by default. No application code, dependencies or database changes
were needed.

Focused owner-local verification (one selected test; expected one pass):

```sh
POSTGRES_DB=gj_ci_verify_11681_owner uv run --locked pytest -q tests/browser/test_controlled.py --browser chromium --browser-channel chrome -k test_phase8_review_no_javascript --tb=short
```

The focused result is pending. The full backend suite and managed browser
execution were not repeated for this test-only correction. GitHub Actions
acceptance remains pending.
