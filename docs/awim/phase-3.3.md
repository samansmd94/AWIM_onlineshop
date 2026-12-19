# AWIM Phase 3.3 — Native internationalization

Status (2026-12-19): Phase 3.3 accepted. Implementation, complete regression suites, three image builds, isolated production image runtime verification, verified backup, original database migration rollout, final read-only audit and all 25 owner acceptance checks are complete. The owner authorized the scoped local commit in Phase 3.3.7. Phase 4 is outside this scope.

## Recovery and baseline

The actual repository was reconnected following the Mac transport interruption. Its root, branch `feature/v2-motion-marketplace`, baseline `e3732a7`, main `730d7d1` and tags `v1.0.0` and `v1.0.1` were verified. A temporary workspace write probe succeeded and the Git index was empty. Existing edits were retained. All templates were compiled after correcting remaining partially converted dynamic text, accessibility labels, form arguments and HTML attributes. Extraction exposed two escaped Unicode message identifiers, an incomplete admin placeholder and one missing error translation; these were corrected before compilation.

The initial Arabic-script audit identified 50 Python files excluding migrations, 65 templates and six active JavaScript files. These counts included editorial content, business data and normalization. The final source extraction and residual scan are the coverage evidence.

## Architecture, implementation and preservation

- Django `gettext`, `gettext_lazy`, `ngettext_lazy`, template `translate` and `blocktranslate`, contextual translations and `JavaScriptCatalog` use English source messages. `locale/fa/LC_MESSAGES` holds both reviewed PO and compiled MO domains; the four files belong together in version control. No custom translation app or additional runtime dependency.
- `LANGUAGE_CODE = 'fa'` and `LOCALE_PATHS` configure Persian by default; no LocaleMiddleware, switcher, language-prefixed URLs or automatic browser negotiation. RTL, Persian display digits, Jalali dates, Toman amounts, typefaces, normalized Persian/English search and existing URL and session isolation behavior remain in use. Controlled English override is available for tests and future authorized work.
- Converted storefront and admin interface labels, model/app metadata, form and validation messages, authentication/cart/checkout/payment workflows, reviews, moderation, dynamic messages, SEO fallback text and department navigation. Review history/reply representations retain meaningful identifiers, action names, product labels and detached historical fallbacks. Catalog and transaction identifiers remain unchanged.
- JavaScript catalog is served at `/translations/javascript/`, before deferred storefront code; admin uses its standard JS catalog. JS messages use named interpolation and readable English fallback if catalog delivery fails. Existing stale-response, duplicate-submit and mini-cart behavior is unchanged by design. No external translation requests.
- Persian product and category content, material/specification values, geographic records, stored order/payment/admin audit reasons, historical migrations and fixtures remain independent of interface translation.

## Final translation audit

| Domain | Active source messages | Translated | Untranslated | Fuzzy | Obsolete |
|---|---:|---:|---:|---:|---:|
| django | 877 | 877 | 0 | 0 | 3 |
| djangojs | 50 | 50 | 0 | 0 | 0 |

All 927 active entries compile. GNU `msgfmt --check --check-format` passed on both source catalogs and their output matched the tracked `.mo` files byte-for-byte. An independent compiled-catalog placeholder comparison checked 58 Django forms and six JavaScript forms with zero mismatches. The catalog scan found no Arabic-script source keys in either compiled domain. The Django plural entry has two Persian forms, with singular and plural English override and named substitution verified; JS has no plural entries and named interpolation is exercised by existing tests. The three obsolete entries record superseded sentence fragments and are omitted from compiled output. Coverage refers to extracted first-party source messages; it is not a claim that stored or authored Persian content is translated into English.

### Specifically retained Persian

- `apps/catalog/awim_curated.py`, `awim_demo.py`, `awim_replacement.py` and catalog management commands contain authored demo/catalog data, image provenance and exact value matching used by existing import/reset behavior. The shipping sample geography command contains Iranian place names. These are stored business values or fixtures.
- `apps/catalog/department_stories.py` and `awim_scenes.py` retain the approved editorial artwork narratives. Exact stored attribute names in `views.py` and illustrative-image markers in `awim_replacement.py`, `templates/components/product_gallery.html` and `product_card.html` are logic operands and must remain Persian.
- `apps/accounts/mobile.py`, `accounts/views.py`, `cart/services.py`, `catalog/models.py`, `catalog/admin.py`, `orders/admin.py`, `reviews/models.py`, `catalog/templatetags/storefront.py` and the two residual JavaScript files retain Persian/Arabic digit or text normalization; punctuation remains appropriate for the locale.
- `orders/services.py`, `payments/services.py` and `catalog/admin.py` retain historical reason/failure/audit text written to records. `catalog/seo.py`, title blocks, base and homepage retain the actual Persian AWIM brand name. Historical migrations, source catalog data and test fixtures were excluded from extraction.
- Public content such as product descriptions, category records and user reviews continues to render as stored. The default RTL experience is the acceptance target; an English public redesign is outside this scope.

## Reproducible translation maintenance

The existing macOS gettext tools were available. The following commands were executed with project settings and the locked environment; no packages were installed. In the owner environment the usual uv cache may be used. The managed session used `UV_CACHE_DIR=/tmp/awim-uv-phase22`.

```bash
uv run --locked python manage.py makemessages -l fa --ignore='.venv/*' --ignore='node_modules/*' --ignore='staticfiles/*' --ignore='static/generated/*' --ignore='media/*' --ignore='generated_images/*' --ignore='*/migrations/*' --ignore='tests/*' --ignore='docs/*' --settings=config.settings.testing
uv run --locked python manage.py makemessages -l fa -d djangojs --ignore='.venv/*' --ignore='node_modules/*' --ignore='staticfiles/*' --ignore='static/generated/*' --ignore='media/*' --ignore='generated_images/*' --ignore='tests/*' --ignore='docs/*' --settings=config.settings.testing
uv run --locked python manage.py compilemessages -l fa --ignore='.venv' --settings=config.settings.testing
```

Validate with `msgfmt --check --check-format --statistics` and compare the temporary output against each checked-in MO file. Review new and fuzzy messages and placeholder names after every extraction. Do not edit compiled binary files by hand. Restart long-running application workers after changing catalogs. CI rejects active fuzzy/untranslated messages and performs the MO comparison before tests. The development Docker service is PostgreSQL only; the Mac Django process uses the repository locale files. The production Dockerfile copies `locale` into its Python runtime image alongside application code; compiled assets are available with non-root execution and no GNU gettext runtime installation. Tailwind asset build passed. Both Compose configurations parse with the relevant environment variables (production syntax checked with temporary dummy values). Actual Docker daemon access was denied by the managed socket permission; remote GitHub Actions and image build have not run. Owner-local build-only check: `docker build -f deploy/Dockerfile .`.

## Metadata migrations and isolated upgrade

All seven migrations consist exclusively of `AlterModelOptions` and/or `AlterField` for translated labels, choice descriptions, help text and validator messages. Choice keys, business data and schema remain unchanged. `sqlmigrate` for each returned `BEGIN;`, descriptive comments followed by `-- (no-op)` for every operation, and `COMMIT;` with no DDL or data statement. The test database applied the complete chain; a focused PostgreSQL test populated a completed purchase, review, moderation and reply, migrated back to the committed baseline, then reapplied all new migrations and verified exact row snapshots of nine business models before and after. All seven migrations remain pending on the original database. The operation inventory below lists every altered model and field.

- `accounts/0006_alter_address_options_alter_otpchallenge_options_and_more.py` — 5 AlterModelOptions, 9 AlterField; SQL no-op, metadata only, isolated upgrade passed.
  - Model options: address, otpchallenge, otpfailure, otpscope, user.
  - address: city, is_default, mobile, owner, postal_code, recipient, street.
  - otpchallenge: consumed_at.
  - user: mobile.

- `accounts/0007_alter_address_mobile_alter_user_mobile.py` — 0 AlterModelOptions, 2 AlterField; SQL no-op, metadata only, isolated upgrade passed.
  - address: mobile.
  - user: mobile.

- `catalog/0007_alter_additionalcategory_options_and_more.py` — 12 AlterModelOptions, 70 AlterField; SQL no-op, metadata only, isolated upgrade passed.
  - Model options: additionalcategory, attribute, attributevalue, category, discount, product, productimage, retiredsku, specification, variant, variantvalue, variationattribute.
  - additionalcategory: category, product.
  - attribute: key, name.
  - attributevalue: attribute, key, name.
  - category: active, created_at, description, name, parent, position, seo_description, seo_title, slug, updated_at.
  - discount: active, created_at, ends_at, kind, product, starts_at, updated_at, value, variants.
  - product: categories, created_at, demo_key, description, featured, kind, primary_category, published_at, reserved_sku, selling_enabled, seo_description, seo_title, slug, status, summary, title, updated_at, variation_attributes.
  - productimage: alt, cover, created_at, file, position, product, updated_at, variant.
  - retiredsku: code.
  - specification: product, value.
  - variant: active, created_at, low_stock_threshold, position, price, product, signature, sku, stock, updated_at, values.
  - variantvalue: value, variant.
  - variationattribute: attribute, product.

- `orders/0004_alter_inventoryreservation_options_and_more.py` — 3 AlterModelOptions, 20 AlterField; SQL no-op, metadata only, isolated upgrade passed.
  - Model options: inventoryreservation, order, orderitem.
  - inventoryreservation: state.
  - order: address_snapshot, created_at, customer, customer_snapshot, discount, expires_at, fulfillment, notes, payment, shipping_fee, shipping_snapshot, subtotal, total, tracking.
  - orderitem: effective, original, quantity, snapshot, subtotal.

- `payments/0003_alter_paymentattempt_options_and_more.py` — 1 AlterModelOptions, 11 AlterField; SQL no-op, metadata only, isolated upgrade passed.
  - Model options: paymentattempt.
  - paymentattempt: amount, authority, created_at, currency, environment, failure, provider, reference, response_code, state, verified_at.

- `reviews/0008_alter_review_options_and_more.py` — 4 AlterModelOptions, 25 AlterField; SQL no-op, metadata only, isolated upgrade passed.
  - Model options: review, reviewmoderationhistory, reviewreply, reviewrevision.
  - review: created_at, customer, evidence, product, published, updated_at, withdrawn_at.
  - reviewmoderationhistory: action, actor, created_at, evidence, reason, review, revision.
  - reviewreply: actor, body, created_at, revision.
  - reviewrevision: approved_at, body, created_at, rating, review, state, title.

- `shipping/0004_alter_city_options_alter_cityrate_options_and_more.py` — 4 AlterModelOptions, 15 AlterField; SQL no-op, metadata only, isolated upgrade passed.
  - Model options: city, cityrate, province, provincerate.
  - city: is_active, name, province.
  - cityrate: city, enabled, estimate, fee, free_threshold.
  - province: is_active, name.
  - provincerate: enabled, estimate, fee, free_threshold, province.

### Owner-local migration procedure

See Phase 3.3.3 below for the historical controlled backup and separately authorized migration runbook. The owner has since successfully applied the seven migrations; do not repeat the rollout. See Phase 3.3.6 for the final audit.

## Rosetta evaluation

AWIM runs Python 3.14.7 and Django 5.2.20. PyPI showed release 0.10.4 (2026-11-14); upstream 0.10.5 documentation and development metadata specify Django >=5.2 and Python >=3.10, with `requests>=2.30.0` and `polib>=1.1.0`. The upstream test matrix pairs Django 5.2 with Python 3.10–3.13 and Python 3.14 with Django 6.0/6.1. Thus the declared minimums allow AWIM's stack, but the exact Python 3.14/Django 5.2 combination is not demonstrated in that matrix or locally tested. The release page and development documentation are at different version points. No installation or dependency resolution was attempted.

Rosetta can edit both project PO domains and automatically regenerate MO files; it requires write access to the catalogs and a worker restart for changes to be visible. It has no application models. The web UI provides translation context and convenience, at the cost of additional dependencies, a writable editing surface, permissions and a separate review process for generated output. Defer introduction. If separately authorized, configure only in development settings with an explicitly restricted route, authenticated superuser/translation group or custom access predicate, Persian only, disabled external suggestions and no production URL. Keep source review, compilation/format validation and committed catalog comparison as the release process. Rosetta itself is not a substitute for source extraction or review.

Authoritative references: [PyPI](https://pypi.org/project/django-rosetta/), [installation and permissions](https://django-rosetta.readthedocs.io/installation.html), [settings](https://django-rosetta.readthedocs.io/settings.html), [usage](https://django-rosetta.readthedocs.io/usage.html), [package metadata](https://github.com/mbi/django-rosetta/blob/develop/pyproject.toml), [test matrix](https://github.com/mbi/django-rosetta/blob/develop/tox.ini).

## Original development database preservation

Read-only ORM verification of `green_jewelry`: eight categories, no child categories, 40 public products, five per department, five archived products, 45 total products, zero public selling-enabled products, Jewelry #13 and Gifts #305 preserved. Historical counts: 17 orders, 18 order items (all 18 retain snapshots), 18 inventory reservations, 16 payment attempts, three reviews, three review revisions, nine moderation records and one management reply. Seven metadata migrations pending. No original records changed.

## Final automated verification and remaining limitations

- PostgreSQL non-browser regression: 412 passed in 46.23 seconds; focused verification 5 passed (four internationalization tests and one isolated metadata migration upgrade), included in the complete suite.
- JavaScript: `node --test tests/*.test.cjs`, four passed, zero failed/skipped. Modified JavaScript syntax verified with `node --check`.
- Ruff lint and formatting, Django checks, migration consistency, both domain extractions and compilation, GNU format checks, production asset build, lockfile consistency and Git whitespace passed. All templates compiled.
- Browser: 66 collected. One managed Chrome launch attempted, stopped on the first setup error: `playwright._impl._errors.TargetClosedError: BrowserType.launch: Target page, context or browser has been closed`, process `SIGABRT` and `Error: kill EPERM`. No browser assertions executed; owner-local verification required. Docker image build also awaits owner-local socket access. No remote CI run is claimed.
- Commercial launch constraints from the prior phases are unchanged.

```bash
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
```

## Phase 3.3.2 — Homepage responsive measurement correction

Owner-local Chrome verification returned 65 passed, 1 failed in 106.02 seconds. The failure was `tests/browser/test_controlled.py::test_awim_homepage_scene_controls_and_responsive_layout[chromium-True]`, at the original line 2242, `assert boxes[first]["y"] == boxes[second]["y"]` (1153.890625 versus 1105.09375 CSS pixels). This was a real owner-local failure, separate from the managed browser startup restriction.

### Investigation and diagnostic evidence

The test uses a JavaScript-enabled context with `reduced_motion="reduce"` and starts on the homepage. It resizes widths 320, 375, 390, 430, 768, 1024, 1440 and 1920, all 900 CSS pixels high. It then checks department order and layout only for widths at or below 680, and checks header bounds at every width. The index pairs `(1,2)`, `(3,4)` and `(5,6)` are Electronics/Fashion, Jewelry/Beauty and Sports/Bags. Home (index 0) and Gifts (index 7) span both columns. The failing owner output does not explicitly identify the width or pair. The failure precedes the subsequent keyboard department selection, brand return and search interaction.

Read-only comparison with `e3732a7` established that department key order, card markup, grid placement, responsive CSS and all sixteen rendered Persian department name/caption strings match the accepted baseline. The homepage, brand hero, department story, home department and scene template changes introduced translation tags only; the department names/captions use lazy gettext with the original Persian strings. `base.html` adds a deferred JavaScript catalog before the motion script; the JavaScript changes are translation/fallback handling and do not alter the resize measurement algorithm or card layout. There is no evidence of incorrect translation resolution or a changed grid arrangement. `assets/css/store.css` uses `font-display: swap`; the original test awaited neither `document.fonts.ready` nor the motion script's asynchronous header measurement. It made eight separate Playwright bounding-box calls for one layout assertion.

An isolated Django test live server (test database only) was examined in the in-app browser, with all eight viewport sizes at 900px height. The diagnostic browser had JavaScript and ordinary motion enabled (not the owner test's reduced-motion emulation); fonts reported loaded. The settled computed grid used two equal columns at the four mobile widths, with these exact CSS pixel values:

| Viewport | Home/Gifts width | Each paired card width | Electronics/Fashion y | Jewelry/Beauty y | Sports/Bags y |
|---|---:|---:|---:|---:|---:|
| 320 × 900 | 288 | 137.6015625 | 1576.28125 | 1781.078125 | 1985.875 |
| 375 × 900 | 337.5 | 162.3515625 | 1579.03125 | 1783.828125 | 1988.625 |
| 390 × 900 | 351 | 169.1015625 | 1579.78125 | 1784.578125 | 1989.375 |
| 430 × 900 | 387 | 187.1015625 | 1581.78125 | 1786.578125 | 1991.375 |

Both cards of every pair had identical y, positive equal width and height, and correct RTL x ordering. At 320 the Electronics and Fashion x values were 166.3984375 and 16; the grid's equal computed columns were 137.602px. At 1440, six equal tracks produced the approved desktop grouping of two, three and three cards; all cards in each row shared y. The same desktop grouping was observed at 768, 1024 and 1920. No production modification was needed to obtain this settled geometry.

Crucially, measured header height was 114.1875px at every mobile width and 65.390625px at every desktop width. The header-height difference is exactly **48.796875px**, matching the owner failure. The motion script schedules `render()` with `requestAnimationFrame` after resize/ResizeObserver/font readiness, and writes `--motion-header` before returning early for reduced motion. In reduced motion the homepage hero's layout height depends directly on that variable. At 320×900 the regular-motion section reserves 1125px (125svh) and the actual inner hero height is 653.8125px. Reconstructing the reduced-motion flow from measured geometry gives 1576.28125 − (1125 − 653.8125) = 1105.09375 for Electronics/Fashion, and using the stale desktop header measurement adds 48.796875, yielding 1153.890625. Both numbers exactly match the owner error. This strongly identifies the first mobile width, 320×900, and Electronics/Fashion as the likely failing pair; the exact owner run was not captured. The demonstrated mechanism is a header-dependent upstream layout shift between separate geometry snapshots, rather than a permanent row-alignment defect. Which event's timing exposed the pre-existing measurement race in the owner run cannot be established; the new deferred catalog adds a script-loading dependency, but no direct causality was measured.

### Scoped correction and verification

Only `tests/browser/test_controlled.py` and this document changed in Phase 3.3.2. After each viewport resize the test waits for document fonts and, for JavaScript-enabled pages, the measured `--motion-header` to equal the actual current header height. It reads all eight department identifiers, rectangles and visibility in one synchronous DOM layout snapshot. Exact y-equality, original width/x/order, full-width and overflow assertions remain. Cards must also be visible and have positive dimensions. Failure context now includes viewport width and identified rectangles. No sleep, added tolerance, skip, changed expected arrangement, or application/CSS/catalog change was needed. No-JavaScript mode waits for fonts and uses the same atomic snapshot but does not wait for a JavaScript variable.

- Focused managed Chrome attempt failed before executing assertions with `TargetClosedError: BrowserType.launch: Target page, context or browser has been closed`, `SIGABRT` and `Error: kill EPERM`. Both parameterizations collect (2/66); no repeated managed launch was attempted. The separate in-app browser inspection above established the settled layout and matching header delta, but does not replace execution of the owner-local reduced-motion and no-JavaScript test variants.
- Full PostgreSQL non-browser regression: 412 passed in 45.61 seconds. Relevant storefront/internationalization subset: 25 passed in 3.05 seconds (included in the full total). JavaScript: 4 passed. Ruff lint/format (185 files), Django checks, migration consistency, dependency lock, production asset build, Git whitespace, modified JS syntax, 69 template compilations and catalog validation/byte comparison all passed. Catalog counts remain 877 Django + 50 JavaScript translated messages, with zero active fuzzy or untranslated entries.
- Read-only original-database confirmation: eight flat categories, 40 public products (five per department), five archived, zero public selling-enabled, IDs #13 and #305 preserved. Historical counts remain unchanged (17 orders, 18 items, 18 reservations, 16 payment attempts, three reviews, three revisions, nine history records, one reply). All seven metadata migrations remain pending and were not applied.

Owner-local focused command (run at least three times to confirm stability), then full regression:

```bash
uv run --locked pytest -q tests/browser/test_controlled.py -k test_awim_homepage_scene_controls_and_responsive_layout --browser chromium --browser-channel chrome --tb=short
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
```

Subsequent owner-local verification passed all three focused runs and the full 66-test browser suite; production image builds also passed. See Phase 3.3.3 for historical checkpoint timings and Phase 3.3.6/3.3.7 for completed final verification.

## Phase 3.3.3 — Controlled migration preparation (2026-12-18)

### Verified acceptance evidence

Owner-local focused responsive browser runs: 2 passed in 4.86s, 2 passed in 3.37s and 2 passed in 3.97s. Owner-local complete Chrome regression: **66 passed in 105.03s**. Owner-local production image builds: **34/34 steps** in 1.4s and 4.3s, with locale copied and image export successful; cached layers used. Both builds are owner-reported, and running the image is a separate check. Phase 3.3.3 reran the complete PostgreSQL non-browser suite after extending the verification utility: 412 passed in 45.52s. Four JavaScript tests passed again in Phase 3.3.3, and no JS has changed. Combined complete suites: 482 successful test executions; focused runs are subsets and not added again. Translation counts remain 877 + 50 active, all translated, with zero active fuzzy/untranslated entries or placeholder mismatches. Previously verified 69 templates, lint, migration, compilation and asset checks remain applicable to unchanged production code.

### Current database and migration identity

Direct read-only Django connection with `config.settings.development`: PostgreSQL engine, `green_jewelry`, configured `127.0.0.1:5432`; SQL reported `green_jewelry`, server address `172.19.0.2`, port 5432, PostgreSQL 17.12 (Debian aarch64), cluster system identifier `7714222304223326245`. Media root is `/Users/saman/Desktop/Tech/Programming/Ai Coding/ProMax AI/AWIM_onlineshop/media`. The hostname/address is informational; the cluster identifier is the durable identity comparison. Docker daemon access is denied at `/Users/saman/.docker/run/docker.sock`, so container ID, project label, current volume and matching dump connection cannot be verified in this managed session. Historical project `greenjewelry-onlineshopproject` and volume `greenjewelry-onlineshopproject_postgres_data` are references only; discover the actual values with the owner commands below.

Current `migrate --plan` matched the owner's seven entries exactly. Re-ran `sqlmigrate` for each, finding only transaction boundaries and 181 no-op comments in total. `makemigrations --check --dry-run` reported no changes. The current files were not edited in this stage. No prior per-file checksum manifest was retained, so historical byte identity cannot be independently established; the plan and operations match prior review and the current chain was re-exercised in isolated PostgreSQL. Record and protect current checksums:

| Migration | Current SHA-256 | No-op operations |
|---|---|---:|
| `shipping.0004_alter_city_options_alter_cityrate_options_and_more` | `d81199685aa747d8ccbafd6dc946e5953a5f9032d076b72e764080029219a602` | 19 |
| `accounts.0006_alter_address_options_alter_otpchallenge_options_and_more` | `298bba92998c04c8a66337c43bb7960a36a580425e2bd121f16d5ca47b9ebca4` | 14 |
| `accounts.0007_alter_address_mobile_alter_user_mobile` | `666818d84e30f9adfb172e09b779a57365df1aa6afae9814b17a669d9b3d18ac` | 2 |
| `catalog.0007_alter_additionalcategory_options_and_more` | `75919b929f65211c291e1d167f1f71b8fff5510218a9aa1b69394d959fbbc0b1` | 82 |
| `orders.0004_alter_inventoryreservation_options_and_more` | `110e4a92292fbea3be538e3016f8dde0249cc704187a4126d800712eb64ba9bd` | 23 |
| `payments.0003_alter_paymentattempt_options_and_more` | `317334fa8d110ebfd87e4f479d188957efe6fdacf497fbf3d287a9654a2b2e69` | 12 |
| `reviews.0008_alter_review_options_and_more` | `16c7a3b884d36282f2c8bbfc8b9f752a13ce61add497ca02ab4bc1f55cad3245` | 29 |

Accounts 0006 depends on accounts 0005 and shipping 0004 and changes translation metadata across address, user and OTP models. Its serialized mobile fields still contain the original Persian validator message and user help text. Accounts 0007 depends on 0006 and finishes translating those two mobile field declarations to English source messages; it preserves the same `\A09[0-9]{9}\Z` validation, length, uniqueness and error codes. Both are required by the existing dependency graph and final model state. Both are no-op SQL; no migration is squashed or rewritten.

### Preservation audit and fingerprint

The existing `fingerprint()` (`gj-preservation-v1`) covers catalog, cart, wishlist, user/address, province/city, discount-variant links and referenced product media. It omitted orders/payments/reviews, shipping rates, other implicit link tables and unreferenced media. Phase 3.3.3 adds a separate `migration_fingerprint()` to `scripts/verification/fingerprint.py`, retaining the original API/output unchanged. Its read-only repeatable-read transaction hashes every managed, non-proxy first-party model in eight business apps, including auto-created link tables and all row fields (including immutable snapshots, review evidence FK and detached references). It excludes migration bookkeeping and Django system tables; hashes all files in the local media tree by relative path and content, records symlinks, and counts missing referenced product images. Input rows and file contents never appear in the report. The focused isolated upgrade regression in `tests/test_reviews.py` compares the original row snapshots and expanded fingerprint across rollback-to-baseline and forward migration, and verifies a changed media file changes the hash. Existing v1 regression also passed (two tests total, already included in full 412).

Read-only observations (two identical reports, not a quiesced backup): 39 tables, 507 regular media files, zero symlinks, zero missing referenced product images. JSON SHA-256 `8efffcb475d5b4c914e2ccfb9315e1cf1060198897827b73dc2a98d0c5d6f111`; media SHA-256 `9624016b3bb118bc88121276a029aedecaa82b76a268278256a3f5d217e6464d`. Observation stayed outside Git in a private temporary directory. Fresh owner-local fingerprint must be taken after all application writers stop. Hash equality validates business rows and media content, not PostgreSQL sequences or system catalogs; the database archive captures these as well.

| Records | Observed count |
|---|---:|
| Main categories / child categories | 8 / 0 |
| Public / archived / all products | 40 / 5 / 45 |
| Public per department | 5 each |
| Selling-enabled products | 0 |
| Variants / product images / specifications | 28 / 46 / 199 |
| Attributes / attribute values / discounts | 88 / 220 / 4 |
| Users (includes staff) / addresses | 4 / 2 |
| Orders / order items with nonempty snapshots / reservations | 17 / 18 / 18 |
| Payment attempts / mock receipts | 16 / 13 |
| Reviews / revisions / moderation records / replies | 3 / 3 / 9 / 1 |
| Provinces / cities / province rates / city rates | 2 / 4 / 1 / 2 |

Jewelry category #13 and Gifts product #305 exist. No original data or migration state was changed. The seven migrations remain pending.

### A. Owner-local backup preparation — stop at the checkpoint

Run from the actual repository in one zsh terminal. Stop the development server (Ctrl-C in its serving terminal), background workers and other app writers, including any other local application instance; leave PostgreSQL/Docker running. Check the development listener (`lsof` returns nonzero if none). Execute one command at a time; stop if any check fails or an unexpected connection/identity appears. These steps do not apply migrations. Do not select a container by historical name alone.

```zsh
lsof -nP -iTCP:8000 -sTCP:LISTEN
docker ps --filter label=com.docker.compose.service=db --filter publish=5432 --format 'table {{.ID}}\t{{.Names}}\t{{.Ports}}\t{{.Label "com.docker.compose.project"}}'
AWIM_DB_CONTAINER=$(docker ps --filter label=com.docker.compose.service=db --filter publish=5432 --format '{{.ID}}')
```

Require one nonempty ID. If there are multiple matches, select the single container mapped to `127.0.0.1:5432` by setting `AWIM_DB_CONTAINER` to that printed ID. Inspect only safe fields (not the whole environment).

```zsh
docker inspect -f 'id={{.Id}} name={{.Name}} project={{index .Config.Labels "com.docker.compose.project"}} service={{index .Config.Labels "com.docker.compose.service"}} image={{.Config.Image}} {{range .Mounts}}{{println .Name .Destination}}{{end}}' "$AWIM_DB_CONTAINER"
docker port "$AWIM_DB_CONTAINER" 5432/tcp
docker exec "$AWIM_DB_CONTAINER" sh -ec 'psql -XAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "show server_version"'
```

Confirm the persistent volume destination `/var/lib/postgresql/data`, actual Compose project and PostgreSQL port/version. Create the private directory under the user's home, outside Git, with no overwrite.

```zsh
umask 077
AWIM_333_BACKUP=$(mktemp -d "$HOME/awim-333-backup.XXXXXXXX")
AWIM_MEDIA_DIR=$(uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c 'from django.conf import settings; print(settings.MEDIA_ROOT)')
printf 'Backup: %s\nMedia: %s\n' "$AWIM_333_BACKUP" "$AWIM_MEDIA_DIR"
AWIM_IDENTITY_CODE='from django.db import connection; c=connection.cursor(); c.execute("select current_database(), (pg_control_system()).system_identifier"); print("|".join(map(str,c.fetchone())))'
uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c "$AWIM_IDENTITY_CODE" > "$AWIM_333_BACKUP/django-identity.txt"
docker exec "$AWIM_DB_CONTAINER" sh -ec 'test "$POSTGRES_DB" = green_jewelry; psql -XAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "select current_database(), (pg_control_system()).system_identifier"' > "$AWIM_333_BACKUP/container-identity.txt"
cmp "$AWIM_333_BACKUP/django-identity.txt" "$AWIM_333_BACKUP/container-identity.txt"
grep -Fx 'green_jewelry|7714222304223326245' "$AWIM_333_BACKUP/django-identity.txt"
```

Check for remaining database clients with the following read-only query (no SQL text or credentials are displayed):

```zsh
docker exec "$AWIM_DB_CONTAINER" sh -ec 'psql -XAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "$1"' sh "select state,count(*) from pg_stat_activity where datname=current_database() and pid<>pg_backend_pid() and backend_type='client backend' group by state"
```

If other connections remain, identify and stop writers before continuing. Record identity/volume and current plan in private metadata files. Use `--verbosity 0` for machine-comparable JSON and check that each command succeeds before proceeding.

```zsh
docker inspect -f 'id={{.Id}} name={{.Name}} project={{index .Config.Labels "com.docker.compose.project"}} {{range .Mounts}}{{println .Name .Destination}}{{end}}' "$AWIM_DB_CONTAINER" > "$AWIM_333_BACKUP/container-metadata.txt"
uv run --locked python manage.py migrate --plan --settings=config.settings.development > "$AWIM_333_BACKUP/migration-plan.txt"
git ls-files --others --exclude-standard -- 'apps/*/migrations/*.py' | xargs shasum -a 256 > "$AWIM_333_BACKUP/migration-files.sha256"
AWIM_FINGERPRINT_CODE='import json; from scripts.verification.fingerprint import migration_fingerprint; print(json.dumps(migration_fingerprint(),sort_keys=True,indent=2))'
uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c "$AWIM_FINGERPRINT_CODE" > "$AWIM_333_BACKUP/before.json"
docker exec "$AWIM_DB_CONTAINER" sh -ec 'test "$POSTGRES_DB" = green_jewelry; pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$AWIM_333_BACKUP/development.dump"
tar -czf "$AWIM_333_BACKUP/media.tar.gz" -C "$AWIM_MEDIA_DIR" .
uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c "$AWIM_FINGERPRINT_CODE" > "$AWIM_333_BACKUP/after-backup.json"
cmp "$AWIM_333_BACKUP/before.json" "$AWIM_333_BACKUP/after-backup.json"
```

Review pre-migration counts and ensure matching reports, no missing referenced media or unexpected links. If a link is present, review its target and backup completeness individually. Use the existing owner state as the comparison baseline. Archive and checksum validation:

```zsh
test -s "$AWIM_333_BACKUP/development.dump" && test -s "$AWIM_333_BACKUP/media.tar.gz" && test -s "$AWIM_333_BACKUP/before.json"
docker exec -i "$AWIM_DB_CONTAINER" pg_restore --list < "$AWIM_333_BACKUP/development.dump" > "$AWIM_333_BACKUP/database-contents.txt"
docker exec -i "$AWIM_DB_CONTAINER" pg_restore --exit-on-error --file=/dev/null < "$AWIM_333_BACKUP/development.dump"
tar -tzf "$AWIM_333_BACKUP/media.tar.gz" > "$AWIM_333_BACKUP/media-contents.txt"
(cd "$AWIM_333_BACKUP" && shasum -a 256 development.dump media.tar.gz before.json after-backup.json django-identity.txt container-identity.txt container-metadata.txt migration-plan.txt migration-files.sha256 database-contents.txt media-contents.txt > SHA256SUMS && shasum -a 256 -c SHA256SUMS)
ls -lh "$AWIM_333_BACKUP"
du -sh "$AWIM_333_BACKUP"
```

`pg_restore --list` checks table-of-contents readability; `--file=/dev/null` reads the archive and generates its SQL output without executing it. `tar -tzf` reads the media archive. These checks are archive validation, not a complete restore rehearsal. Preserve the private directory and report its path, archive sizes, checksum results, fingerprint equality, actual container/project/volume and identity. Do not share the dumps or contents with Git. Stop here for explicit migration authorization; no original-database migration may be executed before successful backup verification.

### Optional isolated restore rehearsal (prepare only)

After archive validation, an owner-local rehearsal can restore to a unique new database in the existing cluster and extract media into the private backup directory. The new name is intentionally different from `green_jewelry`; do not reuse an existing name, and stop if `createdb` fails. These are preparation commands, not executed in the managed session. Retain the rehearsal database; no database or volume deletion is authorized.

```zsh
AWIM_RESTORE_DB="awim_i18n_restore_$(date +%Y%m%d%H%M%S)_$$"
docker exec "$AWIM_DB_CONTAINER" sh -ec 'case "$1" in awim_i18n_restore_*) createdb -U "$POSTGRES_USER" --template=template0 "$1";; *) exit 1;; esac' sh "$AWIM_RESTORE_DB"
docker exec -i "$AWIM_DB_CONTAINER" sh -ec 'case "$1" in awim_i18n_restore_*) pg_restore --exit-on-error -U "$POSTGRES_USER" -d "$1";; *) exit 1;; esac' sh "$AWIM_RESTORE_DB" < "$AWIM_333_BACKUP/development.dump"
mkdir "$AWIM_333_BACKUP/restore-media"
tar -xzf "$AWIM_333_BACKUP/media.tar.gz" -C "$AWIM_333_BACKUP/restore-media"
POSTGRES_DB="$AWIM_RESTORE_DB" AWIM_RESTORE_MEDIA="$AWIM_333_BACKUP/restore-media" uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c 'import json, os; from pathlib import Path; from django.db import connection; from django.test import override_settings; from scripts.verification.fingerprint import migration_fingerprint; assert connection.settings_dict["NAME"].startswith("awim_i18n_restore_")
with override_settings(MEDIA_ROOT=Path(os.environ["AWIM_RESTORE_MEDIA"])):
    print(json.dumps(migration_fingerprint(),sort_keys=True,indent=2))' > "$AWIM_333_BACKUP/restored.json"
cmp "$AWIM_333_BACKUP/before.json" "$AWIM_333_BACKUP/restored.json"
```

The restored fingerprint must match before the rehearsal is considered successful. This is separate from the already passed isolated forward migration test. No original-database migration or restore is authorized here.

### B. Proposed original-database migration — separate owner authorization required

These commands are prepared only. Do not run until the backup checkpoint has been accepted and explicit migration authorization is given. Keep all writers stopped and reuse the same zsh variables. Reconfirm exact identities and checksum integrity, compare fresh pre-migration fingerprint with backed-up one, and verify migration plan equality with the saved plan. A difference requires a fresh investigation/backup.

```zsh
(cd "$AWIM_333_BACKUP" && shasum -a 256 -c SHA256SUMS)
shasum -a 256 -c "$AWIM_333_BACKUP/migration-files.sha256"
uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c "$AWIM_IDENTITY_CODE" > "$AWIM_333_BACKUP/reconfirmed-django-identity.txt"
docker exec "$AWIM_DB_CONTAINER" sh -ec 'test "$POSTGRES_DB" = green_jewelry; psql -XAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "select current_database(), (pg_control_system()).system_identifier"' > "$AWIM_333_BACKUP/reconfirmed-container-identity.txt"
cmp "$AWIM_333_BACKUP/django-identity.txt" "$AWIM_333_BACKUP/reconfirmed-django-identity.txt"
cmp "$AWIM_333_BACKUP/container-identity.txt" "$AWIM_333_BACKUP/reconfirmed-container-identity.txt"
uv run --locked python manage.py migrate --plan --settings=config.settings.development > "$AWIM_333_BACKUP/reconfirmed-plan.txt"
cmp "$AWIM_333_BACKUP/migration-plan.txt" "$AWIM_333_BACKUP/reconfirmed-plan.txt"
cat "$AWIM_333_BACKUP/reconfirmed-plan.txt"
uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c "$AWIM_FINGERPRINT_CODE" > "$AWIM_333_BACKUP/reconfirmed-before.json"
cmp "$AWIM_333_BACKUP/before.json" "$AWIM_333_BACKUP/reconfirmed-before.json"
```

Confirm exactly the seven listed migrations. Only after separate authorization:

```zsh
uv run --locked python manage.py migrate --settings=config.settings.development
uv run --locked python manage.py migrate --check --settings=config.settings.development
uv run --locked python manage.py showmigrations --plan --settings=config.settings.development
uv run --locked python manage.py check --settings=config.settings.development
uv run --locked python manage.py makemigrations --check --dry-run --settings=config.settings.development
uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c "$AWIM_FINGERPRINT_CODE" > "$AWIM_333_BACKUP/after.json"
cmp "$AWIM_333_BACKUP/before.json" "$AWIM_333_BACKUP/after.json"
shasum -a 256 "$AWIM_333_BACKUP/before.json" "$AWIM_333_BACKUP/after.json"
```

All migrations must be applied, checks pass, and fingerprints identical before starting writers. Catalog and history counts can be confirmed using this read-only command both before backup and after migration; it asserts the business invariants without printing record data:

```zsh
uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c '
from django.db import connection, transaction
from django.db.models import Count
from apps.catalog.models import Category, Product
from apps.orders.models import Order, OrderItem, InventoryReservation
from apps.payments.models import PaymentAttempt
from apps.reviews.models import Review, ReviewRevision, ReviewModerationHistory, ReviewReply
with transaction.atomic():
    with connection.cursor() as c:
        c.execute("SET TRANSACTION ISOLATION LEVEL REPEATABLE READ, READ ONLY")
        c.execute("select current_database(), (pg_control_system()).system_identifier")
        assert c.fetchone() == ("green_jewelry", 7714222304223326245)
    assert Category.objects.count() == 8 and Category.objects.filter(parent__isnull=False).count() == 0
    assert Product.objects.count() == 45 and Product.objects.filter(status="archived").count() == 5
    counts = dict(Product.objects.filter(status="published").values("primary_category__slug").annotate(total=Count("pk")).values_list("primary_category__slug", "total"))
    assert counts == {f"awim-{key}": 5 for key in ("electronics", "fashion", "jewelry", "beauty", "home", "sports", "bags", "gifts")}
    assert not Product.objects.filter(selling_enabled=True).exists()
    assert Category.objects.filter(pk=13, slug="awim-jewelry").exists()
    assert Product.objects.filter(pk=305, primary_category__slug="awim-gifts").exists()
    assert [m.objects.count() for m in (Order, OrderItem, InventoryReservation, PaymentAttempt, Review, ReviewRevision, ReviewModerationHistory, ReviewReply)] == [17, 18, 18, 16, 3, 3, 9, 1]
    assert OrderItem.objects.exclude(snapshot={}).count() == 18
    print("Original catalog and historical counts verified.")'
```

If any assertion or comparison fails, keep writers stopped and investigate before accepting or restarting the site. No reset/fake migration or restore into the original database is authorized.

### C. Isolated production image translation runtime

At the Phase 3.3.3 checkpoint, owner-local builds had succeeded twice. Managed Docker API access was denied. The owner subsequently passed the image runtime and non-root assertions in Phase 3.3.7; the commands below are retained for reproducibility. A host-side smoke run using production settings and dummy credentials already passed both MO file checks, representative Persian and controlled English lookups, JS catalog HTTP response and zero opened database connections. The following equivalent image-only verification builds/tags a local image (cached if unchanged), runs with no network or ports, no mounted volumes, dummy credentials and the existing Dockerfile user. It neither contacts the original database nor deploys a service.

```zsh
docker build -t awim-i18n-verification:local -f deploy/Dockerfile .
docker image inspect -f '{{.Config.User}}' awim-i18n-verification:local
docker run --rm --network none -i --entrypoint /app/.venv/bin/python \
  -e DJANGO_SETTINGS_MODULE=config.settings.production \
  -e DJANGO_SECRET_KEY=awim-isolated-runtime-secret-only \
  -e OTP_DIGEST_SECRET=awim-isolated-otp-secret-not-production \
  -e DJANGO_ALLOWED_HOSTS=localhost \
  -e POSTGRES_DB=awim_i18n_probe -e POSTGRES_USER=awim_i18n_probe \
  -e POSTGRES_HOST=127.0.0.1 -e POSTGRES_PASSWORD=isolated-not-used \
  awim-i18n-verification:local - <<'PY'
import json
import os
from pathlib import Path
import django
django.setup()
from django.conf import settings
from django.db import connections
from django.test import RequestFactory
from django.utils.translation import gettext, override
from django.views.i18n import JavaScriptCatalog
from apps.reviews.models import ReviewReply
assert os.geteuid() == 10001 and os.getegid() == 10001
for domain in ('django', 'djangojs'):
    assert (Path(settings.LOCALE_PATHS[0]) / 'fa' / 'LC_MESSAGES' / f'{domain}.mo').is_file()
with override('fa'):
    assert gettext('Access denied') == 'دسترسی مجاز نیست'
    assert str(ReviewReply._meta.verbose_name_plural) == 'پاسخ‌های مدیریت'
    response = JavaScriptCatalog.as_view()(RequestFactory().get('/translations/javascript/'))
    assert response.status_code == 200
    assert 'Recent searches' in response.content.decode()
    assert json.dumps('جستجوهای اخیر') in response.content.decode()
with override('en'):
    assert gettext('Access denied') == 'Access denied'
    assert str(ReviewReply._meta.verbose_name_plural) == 'Management replies'
assert connections['default'].connection is None
print('PASS: non-root image, Persian and English translations, JS catalog, no DB connection')
PY
```

### D. Owner acceptance after separate migration authorization

After successful post-migration fingerprint equality and checks, start normal development with `uv run --locked python manage.py runserver 127.0.0.1:8000 --settings=config.settings.development`. Open `http://127.0.0.1:8000/`. Review the checklist below without changing original catalog/history: read-only navigation, search, product detail, motion, responsive layout, department grid, Persian RTL and labels, image rendering, admin list/labels and existing account/orders/history/management-reply display with authorized access. Normal signing in may write audit/session/OTP records, so perform it only after the preservation comparison. Product creation/editing/deletion, review mutation, quantity/cart checkout and payment operations with purchasable stock must be verified via isolated automated fixtures, which already passed; keep all original products selling-disabled. Do not create test orders or activate selling to facilitate acceptance.

## Owner acceptance checklist

1. Persian storefront and admin labels, default RTL typography and Persian digits.
2. Homepage and all eight department motion pages, desktop and mobile.
3. Search normalization in Persian/English, suggestions, filters and comparison.
4. Product card, product detail, gallery, variant selection and quick view.
5. Mobile purchase panel, cart, mini-cart, wishlist and saved items.
6. OTP sign-in, countdown, resend and validation; account profile and addresses.
7. Checkout, order filters, payment test state and historical order details.
8. Review creation, moderation, reply and protected historical fallback.
9. Admin category list, product editing, deletion/cancellation and form errors.
10. Catalog preservation, selling disabled, no public indexing or payment activation.

## Phase 3.3.6 — Final closure recovery (2026-12-19)

The original Mac workspace reconnected successfully after Phase 3.3.5 timed out. The repository root, `feature/v2-motion-marketplace`, committed baseline `e3732a7`, main `730d7d1`, release tags `v1.0.0` and `v1.0.1`, and empty Git index were confirmed. No implementation or rollout was repeated.

### Final regression and acceptance evidence

The complete PostgreSQL (412), owner-local Chrome (66), and JavaScript (4) suites passed, totaling 482 successful executions; all three focused browser stability runs passed. Both owner-local Docker builds succeeded. Both gettext domains were revalidated in this audit: 877 Django and 50 JavaScript messages, zero active fuzzy/untranslated entries; compiled MO files matched fresh `msgfmt --check --check-format` output byte for byte. Prior placeholder checks and 69-template compilation remain applicable to unchanged production code. English source messages, centralized Persian catalogs, default `fa` locale (no public language switcher), Persian RTL/digits/Jalali/Toman conventions and intentional Persian business content remain the implementation standard. AGENTS.md records permanent requirements. Dependency and lockfiles are unchanged; Rosetta deferred.

All 19 original owner acceptance checks passed. The owner also confirmed **6/6 post-migration checks**: Persian homepage, product listing/detail, Persian product administration labels, review moderation history, management replies, and absence of unexpected errors or English interface messages. All nine migration verification checks passed per owner report. Total owner acceptance: **25/25**.

### Backup, rollout and final read-only database audit

The owner verified the private backup at `/Users/saman/awim-333-backup.kE5cxdk7`, database `green_jewelry`, PostgreSQL 17.12, system identifier `7714222304223326245`, container `greenjewelry-onlineshopproject-db-1`, volume `greenjewelry-onlineshopproject_postgres_data`, development settings `config.settings.development`. Archives: database 218 KB, media 6.2 MB. Directory permission 0700 and backup files 0600 independently observed. SHA-256 checks for database dump, media archive and before.json passed again read-only. Owner verified archive readability. All four saved fingerprints (`before.json`, `after-backup.json`, `pre-migration.json`, `after-migration.json`) compare byte-for-byte identical. A full restore rehearsal was intentionally not performed for these seven metadata-only migrations. Archive readability and checksum validation passed. Backup retained at its original path; no archive copied into Git.

Owner applied shipping 0004, accounts 0006/0007, catalog 0007, orders 0004, payments 0003 and reviews 0008 with OK. This audit independently confirmed matching database/cluster identity, no planned migrations, zero Django system check issues and no migration consistency changes. All seven migration file checksums match Phase 3.3.3 recorded values. No migration executed during this closure.

The current broader `migration_fingerprint()` matches the original pre-migration backup across all 39 covered tables and the complete 507-file media tree (zero missing referenced product images; zero symlinks). Read-only audit found eight main departments, zero subcategories, **39 public products and six archived (45 total)**, no selling-enabled products, five public products in each department except Gifts (four). Jewelry category #13 and Gifts product #305 retained. The latter is archived; its recorded last update was 2026-12-18 12:27:54 UTC (15:57:54 Tehran), before the backup (16:29 Tehran, 2026-12-18). A product-specific admin change log also predates the backup. The owner explicitly confirmed that #305 should remain archived. This corrects the expected 40 public/five archived count; no migration-related or subsequent change to fingerprinted data was detected. No catalog edits were made.

Historical counts independently confirmed: 17 orders; 18 order items with nonempty snapshots; 18 inventory reservations; 16 payment attempts; three reviews; three revisions; nine moderation records; one management reply. All covered historical data hashes match the pre-migration backup. Owner acceptance activity did not require a fingerprint exception in the observed read-only audit.

### Production runtime verification

**PASS — owner-local production image runtime verification, supplied in Phase 3.3.7.** All three owner-local image builds succeeded. The third `docker build -t awim-i18n-verification:local -f deploy/Dockerfile .` completed 34/34 steps in 0.6 seconds. Image configuration SHA-256: `cc4a0e3fda1fc3e56a5ab80f178ff1cabb8615671dc440e2193440d31f6e37fb`; manifest list SHA-256: `90822869d082278041b8c5b4a6a411a699d0648920831584a3f4f4101cc7ab95`.

The owner ran the Section C isolated runtime probe with dummy credentials, `--network none` and no published ports. Exact final terminal output:

```text
PASS: Non-root image, Persian and English translations, JS catalog, no database connection.
```

The successful assertions establish UID/GID 10001, both Persian compiled MO files in the image, representative Persian application and model metadata translations, controlled English source lookups, Persian JavaScript catalog availability, and no default database connection. Managed Docker socket access was previously denied; these image checks are explicitly owner-verified and were not repeated. The earlier host-side smoke probe also passed. No deployment or original database access occurred during the runtime probe.

### Final repository audit and commit preparation

Current Git working tree exactly matches the 133 unique paths in the inventory below: 120 modified, 13 new, zero deleted. The four historical audit files exist separately and are excluded. Both MO/PO catalog pairs, seven new migrations, measurement-only browser correction, fingerprint utility and its test coverage, CI/Docker locale integration, and documentation are accounted for. Git whitespace check passed. The scoped scan found no private key/common token signatures, database dumps, backup archives or environment files among proposed paths. No dependency changes. At the Phase 3.3.6 checkpoint the index was empty. The exact audited path list is prepared at `/tmp/awim-phase-3.3-commit-paths.txt`; its 133 entries are identical to the inventory. Phase 3.3.7 received explicit local commit authorization and successful runtime evidence. Authorized commit message: `Implement AWIM centralized Persian internationalization`. Push, merge, tag changes, deployment and Phase 4 remain outside authorization.

## Repository scope

All existing four historical audit files remain local and excluded: `docs/awim/stage-d10-development-dry-run.txt`, `stage-d7-catalog-dry-run.txt`, `stage-d8-cleanup-audit.txt`, `stage-d9-cleanup-audit.txt`. Proposed scope contains application source, template and static JS changes, four locale assets, seven metadata migrations, CI/Dockerfile maintenance, the test changes and the documentation. Lockfiles and dependencies are unchanged. Git index remains empty. No credentials, backups, database dumps, media or ephemeral artifacts are included. No staging, commit, push, merge, tag changes or deployment.

### Exact proposed scope

120 modified, 13 new, zero deleted; 133 paths total. Two new binaries (compiled MO). Path categories: .github 1, AGENTS.md 1, README.md 1, apps 46, config 2, deploy 1, docs 2, locale 4, scripts 1, static 6, templates 64, tests 4. Credential-signature scan (private keys, common AWS, GitHub and OpenAI token patterns) matched no proposed text file. This is a scoped signature check, not a guarantee of absence of every possible secret.

```text
.github/workflows/verify.yml
AGENTS.md
README.md
apps/accounts/admin.py
apps/accounts/apps.py
apps/accounts/forms.py
apps/accounts/migrations/0006_alter_address_options_alter_otpchallenge_options_and_more.py
apps/accounts/migrations/0007_alter_address_mobile_alter_user_mobile.py
apps/accounts/mobile.py
apps/accounts/models.py
apps/accounts/otp_models.py
apps/accounts/views.py
apps/cart/services.py
apps/cart/views.py
apps/catalog/admin.py
apps/catalog/apps.py
apps/catalog/departments.py
apps/catalog/images.py
apps/catalog/migrations/0007_alter_additionalcategory_options_and_more.py
apps/catalog/models.py
apps/catalog/seo.py
apps/catalog/services.py
apps/catalog/views.py
apps/notifications/sms.py
apps/orders/admin.py
apps/orders/apps.py
apps/orders/migrations/0004_alter_inventoryreservation_options_and_more.py
apps/orders/models.py
apps/orders/services.py
apps/orders/views.py
apps/payments/apps.py
apps/payments/gateway.py
apps/payments/migrations/0003_alter_paymentattempt_options_and_more.py
apps/payments/models.py
apps/payments/services.py
apps/payments/views.py
apps/reviews/admin.py
apps/reviews/apps.py
apps/reviews/forms.py
apps/reviews/migrations/0008_alter_review_options_and_more.py
apps/reviews/models.py
apps/reviews/services.py
apps/reviews/views.py
apps/shipping/admin.py
apps/shipping/apps.py
apps/shipping/migrations/0004_alter_city_options_alter_cityrate_options_and_more.py
apps/shipping/models.py
apps/shipping/services.py
apps/wishlist/views.py
config/settings/base.py
config/urls.py
deploy/Dockerfile
docs/awim/phase-3.3.md
docs/deployment-runbook.md
locale/fa/LC_MESSAGES/django.mo
locale/fa/LC_MESSAGES/django.po
locale/fa/LC_MESSAGES/djangojs.mo
locale/fa/LC_MESSAGES/djangojs.po
scripts/verification/fingerprint.py
static/accounts/countdown.js
static/accounts/geography.js
static/accounts/otp-auto.js
static/awim/storefront/interactive.js
static/catalog/admin.js
static/storefront/store.js
templates/400.html
templates/403.html
templates/403_csrf.html
templates/404.html
templates/500.html
templates/accounts/account_layout.html
templates/accounts/address_delete.html
templates/accounts/addresses.html
templates/accounts/auth_layout.html
templates/accounts/dashboard.html
templates/accounts/form.html
templates/accounts/sign_in.html
templates/accounts/sign_out.html
templates/accounts/verify.html
templates/admin/catalog/archive.html
templates/admin/catalog/product/change_form.html
templates/admin/catalog/product/delete_confirmation.html
templates/admin/catalog/product/delete_selected.html
templates/admin/catalog/product/reconfigure.html
templates/admin/catalog/save_error.html
templates/base.html
templates/catalog/compare.html
templates/catalog/detail.html
templates/catalog/info.html
templates/catalog/list.html
templates/catalog/quick_panel.html
templates/catalog/results.html
templates/components/awim_brand_hero.html
templates/components/awim_department_story.html
templates/components/awim_home_department.html
templates/components/awim_scenes.html
templates/components/checkout_delivery.html
templates/components/checkout_item.html
templates/components/checkout_step.html
templates/components/checkout_stepper.html
templates/components/checkout_totals.html
templates/components/confirm_dialog.html
templates/components/footer.html
templates/components/form_fields.html
templates/components/gallery_controls.html
templates/components/header.html
templates/components/primary_links.html
templates/components/product_card.html
templates/components/product_gallery.html
templates/components/toasts.html
templates/home.html
templates/orders/checkout.html
templates/orders/detail.html
templates/orders/history.html
templates/payments/callback.html
templates/payments/mock.html
templates/reviews/admin.html
templates/reviews/form.html
templates/reviews/history.html
templates/reviews/public.html
templates/reviews/results.html
templates/reviews/withdraw.html
templates/shopping/cart.html
templates/shopping/cart_summary.html
templates/shopping/clear.html
templates/shopping/favorite.html
templates/shopping/quantity.html
templates/shopping/row.html
templates/shopping/wishlist.html
tests/browser/test_controlled.py
tests/otp-coordination.test.cjs
tests/test_i18n.py
tests/test_reviews.py
```
