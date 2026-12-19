# AWIM Phase 4 — launch readiness and bilingual storefront

## Roadmap

The accepted AWIM foundation through Phase 3.3 supports a single-vendor retailer in Iran. The owner selects products manually, obtains supplier quotes, determines prices and availability, and manages the catalog in Django administration.

| Phase | Immediate commercial launch |
|---|---|
| 0–3.3 | Accepted e-commerce and discovery foundation |
| 4 | Final website readiness and bilingual support |
| 5 | Kavenegar SMS, Zarinpal payment and commercial shipping configuration |
| 6 | Manual commercial product preparation |
| 7 | Production deployment |
| 8 | Torob onboarding and commercial launch |

The advanced roadmap remains deferred for future development: product intelligence, automated discovery and commercial catalog imports, supplier and procurement management, hybrid inventory, automated pricing, multi-vendor marketplace/checkout/commissions/settlements, additional sales channels, advanced analytics and advanced AI/motion experiences.

## Recovery and audit

Baseline 530433e79d9c98870fc7d32ebad5fc926943a491, feature/v2-motion-marketplace. The recovered tree contained four configuration changes implementing explicit language infrastructure. The remaining catalog, rendering, tests and documentation were implemented directly in the repository.

Existing commerce implementation and regression coverage were reviewed. No commerce architecture rewrite was warranted.

| Area | Existing implementation and coverage |
|---|---|
| Catalog and inventory | Product/variant publication, disabled selling, availability, promotional pricing, stock/reservation guards; test_catalog*, test_storefront, test_orders |
| Cart, wishlist and merge | Session and authenticated cart, updates, removal, saved items, limits, stale prices and concurrent mutations; test_shopping |
| Customer identity | Iranian mobile normalization, OTP expiry/retry and restricted attempts, account separation, profile and address ownership; test_customer_accounts and test_mobile_migration |
| Checkout and shipping | Server-side quotes, profile/address validation, shipping rules, order idempotency, immutable snapshots, reservations and expiration; test_orders |
| Payment | Mock payment, ownership, Rial conversion at provider boundary, retries, duplicate callbacks, ambiguous results and reconciliation, stock finalization; test_payments, test_zarinpal, test_payment_transport |
| Order management | Customer history, eligible cancellation, staff processing and historical record protection; test_orders, test_reviews |

External SMS, real gateway verification and commercial shipping rates are Phase 5. Real product sourcing, licensing, pricing, stock and activation are Phase 6. Deployment and Torob are later phases. The existing preview catalog remains unavailable for purchasing.

## Internationalization

Persian is the default even when Accept-Language requests English. Explicit CSRF-protected POST to the Django language-selection endpoint uses the native safe redirect logic, a one-year HTTP-only SameSite=Lax language cookie, and Secure in production. The middleware activates only supported values and retains Persian administration. URLs, callback route, sessions, carts, monetary values and order snapshots are unchanged. Private responses and JavaScript catalogs vary by cookie and use no-store; HTMX history snapshots are disabled to avoid stale language fragments.

Desktop navigation and the mobile navigation menu offer FA/EN controls with native keyboard-operable buttons and active-state indication. HTML language/direction, interface gettext, JavaScript catalog, number formatting and date presentation follow the selected language. English uses Latin digits and Gregorian dates in Asia/Tehran; Persian uses Persian digits and Jalali dates. Toman is retained. Historical snapshots, customer-generated content, geography, identifiers and untranslated product content remain in their original form.

The additive catalog migration 0008 adds optional English content (blank strings for existing rows), editable in the existing Persian administration:

- Product: title_en, summary_en, description_en, seo_title_en, seo_description_en.
- Category: name_en, description_en, seo_title_en, seo_description_en.
- Attribute and AttributeValue: name_en.

The localized properties fall back to original content per field. Search includes supplied English product/specification text alongside original content, with the existing visibility rules and bounded typo matching. Product cards, detail, quick view, comparison, cart and current checkout titles use presentation properties. Existing canonical names and attributes remain the basis of commercial quotes and snapshots. No automatic translation or invented specifications are supplied.

## Database preservation and migration

The read-only fingerprint on the original database, excluding fields not yet present in its schema, exactly matched the Phase 3.3 backup across all 39 covered tables and 507 media files. Database green_jewelry, cluster 7714222304223326245. There are 39 published and 6 archived products, including archived Gifts #305. The accepted eight departments, historical orders, payments, reservations and review evidence are preserved. No original migration has been applied.

SQL review shows only eleven ADD COLUMN operations with empty-string initialization and subsequent default removal. Existing records, money, selling state and SKUs are untouched. Isolated PostgreSQL migration regression covers historical data preservation with the shared schema projection, plus blank English fields after forward migration.

After owner acceptance and separate migration authorization, stop application writers but keep PostgreSQL running. From the actual repository, use the following individually executable zsh commands. Keep the existing Phase 3.3 backup intact.

```zsh
umask 077
AWIM_BACKUP_DIR=$(mktemp -d "$HOME/awim-phase4-backup.XXXXXXXX")
docker compose -p greenjewelry-onlineshopproject exec -T db sh -ec 'psql -XAt -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "select current_database(), system_identifier from pg_control_system()"'
docker inspect -f '{{range .Mounts}}{{println .Name .Destination}}{{end}}' "$(docker compose -p greenjewelry-onlineshopproject ps -q db)"
docker compose -p greenjewelry-onlineshopproject exec -T db sh -ec 'test "$POSTGRES_DB" = green_jewelry && pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$AWIM_BACKUP_DIR/development.dump"
docker compose -p greenjewelry-onlineshopproject exec -T db pg_restore --file=/dev/null < "$AWIM_BACKUP_DIR/development.dump"
tar -czf "$AWIM_BACKUP_DIR/media.tar.gz" media
tar -tzf "$AWIM_BACKUP_DIR/media.tar.gz" > /dev/null
(cd "$AWIM_BACKUP_DIR" && shasum -a 256 development.dump media.tar.gz > SHA256SUMS && shasum -a 256 -c SHA256SUMS)
uv run --locked python manage.py shell --settings=config.settings.development -c 'from scripts.verification.fingerprint import migration_fingerprint; import json; print(json.dumps(migration_fingerprint(exclude_fields={"name_en","title_en","summary_en","description_en","seo_title_en","seo_description_en"}),sort_keys=True))' > "$AWIM_BACKUP_DIR/before.json"
uv run --locked python manage.py migrate --plan --settings=config.settings.development
```

Confirm database/cluster/volume identity and that only catalog.0008 is pending. With separate owner authorization:

```zsh
uv run --locked python manage.py migrate --settings=config.settings.development
uv run --locked python manage.py migrate --plan --settings=config.settings.development
uv run --locked python manage.py check --settings=config.settings.development
uv run --locked python manage.py shell --settings=config.settings.development -c 'from scripts.verification.fingerprint import migration_fingerprint; import json; print(json.dumps(migration_fingerprint(exclude_fields={"name_en","title_en","summary_en","description_en","seo_title_en","seo_description_en"}),sort_keys=True))' > "$AWIM_BACKUP_DIR/after.json"
cmp "$AWIM_BACKUP_DIR/before.json" "$AWIM_BACKUP_DIR/after.json"
```

Do not start writers until verification passes. The new English fields may then be edited deliberately.

## Owner acceptance

Use isolated purchasing test fixtures via the browser regression suite. Do not enable the original preview catalog to exercise purchase flows. Managed Chrome startup failed with TargetClosedError (SIGABRT, kill EPERM); managed Docker socket access was denied. Run locally:

```zsh
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
docker build -t awim-phase4-verification:local -f deploy/Dockerfile .
```

After authorized migration, inspect the normal development website: Persian default, desktop/mobile selectors, English LTR, Persian RTL, preserved page and preference, listing and product fallback, search, filters, quick view, cart and wishlist, account pages, date/digit formatting, unchanged motion. Use isolated fixture browser tests for variable selection, add/update/remove/merge, authentication, checkout/shipping, mock success/failure, order history and staff processing. Check English interface validation and JavaScript messages; stored Persian business content is expected until the owner supplies translations. Real commercial services remain disabled.

## Verification

- PostgreSQL non-browser regression: 418 passed in 48.60 seconds (the migration tests use isolated PostgreSQL and the current leaf schema is restored after historical migration checks).
- JavaScript: 4 passed, 0 failed.
- Browser: 67 collected. Managed Chrome aborted at startup with TargetClosedError / SIGABRT / kill EPERM, before application assertions ran. Owner-local browser acceptance remains pending.
- Django system checks: zero issues; migration consistency: no changes detected. Original database plan contains only catalog.0008.
- Ruff lint and formatting: passed (186 files formatted).
- JavaScript syntax, production asset build (Tailwind 4.3.5, 45 ms) and Git whitespace checks: passed.
- Translation extraction, compilation, msgfmt format/placeholder checks and compiled byte comparisons: passed. Django: 887 translated messages; Django JavaScript: 50 translated messages. No active fuzzy or untranslated entries.
- Host-side production settings smoke test: secure language cookie, both compiled catalogs, Persian default, explicit English response and no database connection passed. Docker build and image runtime verification require owner-local execution (Docker API permission denied).
- No dependency or lockfile changes. No files staged or committed.

The recovered implementation exposed no confirmed commercial workflow defect in the isolated regression. The initial test failures concerned migration test model/schema alignment and test request setup (CSRF database fixture, fresh checkout token); these were corrected without weakening assertions or changing the financial services.

## Isolated production runtime check

After building the image above, run the following without publishing ports, mounting media or connecting to the development database.

```zsh
docker run --rm --network none --entrypoint /app/.venv/bin/python -e DJANGO_SETTINGS_MODULE=config.settings.production -e DJANGO_SECRET_KEY=awim-isolated-runtime-secret-only -e OTP_DIGEST_SECRET=awim-isolated-otp-secret-not-production -e DJANGO_ALLOWED_HOSTS=localhost -e POSTGRES_DB=awim_phase4_probe -e POSTGRES_USER=awim_phase4_probe -e POSTGRES_HOST=127.0.0.1 -e POSTGRES_PASSWORD=isolated-not-used awim-phase4-verification:local -c 'import os,django; django.setup(); from django.conf import settings; from django.db import connections; from django.test import RequestFactory; from django.http import HttpResponse; from django.utils.translation import gettext; from config.middleware import StorefrontLanguageMiddleware; from pathlib import Path; assert os.geteuid()==10001; assert settings.LANGUAGE_COOKIE_SECURE; assert all((Path(settings.LOCALE_PATHS[0])/"fa"/"LC_MESSAGES"/(d+".mo")).is_file() for d in ("django","djangojs")); middleware=StorefrontLanguageMiddleware(lambda request:HttpResponse(gettext("Access denied"))); req=RequestFactory().get("/"); req.admin_context=False; assert middleware(req).content.decode()=="دسترسی مجاز نیست"; req.COOKIES[settings.LANGUAGE_COOKIE_NAME]="en"; assert middleware(req).content.decode()=="Access denied"; assert connections["default"].connection is None; print("PASS: non-root image, secure language selection, both catalogs, no DB connection")'
```

## Owner acceptance checklist

- [ ] Persian storefront appearance and default RTL.
- [ ] Desktop and mobile language selection, current page and persistence.
- [ ] English LTR appearance, Latin digits and Gregorian dates.
- [ ] Switching back to Persian, Persian digits and Jalali dates.
- [ ] Product listings, details, quick view and comparison.
- [ ] Optional English content and Persian fallback.
- [ ] Add-to-cart and variant selection (isolated fixtures).
- [ ] Cart quantity changes and removal (isolated fixtures).
- [ ] OTP authentication and guest cart merge (isolated fixtures).
- [ ] Checkout, address and shipping (isolated fixtures).
- [ ] Mock payment success and failure (isolated fixtures).
- [ ] Customer order history.
- [ ] Administrative order processing (isolated fixtures).
- [ ] Mobile purchasing and mini-cart (isolated fixtures).
- [ ] Existing homepage and department motion.

## Phase 4.3 — targeted bilingual interface refinement

The owner verified Phase 4.1 with 418 PostgreSQL, 67 Chrome browser and 4 JavaScript passes, a successful production build, and the authorized catalog.0008 migration. The Phase 4 backup is `/Users/saman/awim-phase4-backup.hBiIMOIk`. The migration commands above are retained as historical rollout documentation. The completed migration must not be repeated or reversed.

### Root causes and corrections

- Header: the base navigation used unrestricted flex wrapping, cumulative fixed-size controls and independent collapse thresholds. The language selector could be left alone on a new row; the search form could also fall below the other controls. The compact menu previously exposed another selector while the header selector was visible. The responsive header now uses a non-wrapping main row at 640px and above, a flexible 9rem-minimum search, coordinated compact navigation at 1360px and below, and a dedicated mobile language control. Existing search, forms, cookies, redirect handling and JavaScript are unchanged. Only the mobile search form starts a second row.
- Footer: the image source unconditionally referenced the Persian horizontal brand asset. The selected language now chooses the matching approved English or Persian SVG with its original aspect ratio. English sizing keeps the symbol legible and fits the brand column.
- Home control: the selector beside Electronics came from the homepage's hardcoded Persian brand label. It now uses the existing translated Home message (خانه / Home). Department and detail breadcrumb links already used gettext and are verified without changing their routing. The department and detail title suffix now localizes AWIM; eight editorial hero accessibility descriptions use gettext with their original Persian wording.
- Department artwork: the shared story art used physical left/right coordinates while the copy followed document direction. Logical inline positioning preserves the original RTL coordinates and places the same imagery on the right in LTR. English desktop copy is limited to 45% of the content area, and the glow follows the art. The English mobile composition reserves a flexible artwork row above the text row to accommodate longer headings. Persian mobile insets, palettes, image files, motion timing, JavaScript, and frame compositing remain unchanged.

### Responsive rules

| Viewport | Navigation | Language control | Search |
|---|---|---|---|
| Up to 639px | Hamburger | Inside hamburger | Dedicated second row |
| 640–1360px | Hamburger | Main row | Flexible main row |
| 1361px and above | Full desktop links and categories | Main row | Flexible main row |

The existing 767px mobile bottom navigation and 1100px logout placement remain in force. Both languages use the same header thresholds. The desktop threshold allows room for longer English labels and the authenticated header. Browser measurements of the new breakpoints could not be completed in the managed session, so owner-local tests remain required.

### Verification

- Original database read-only verification: green_jewelry, cluster 7714222304223326245. Eight categories, zero subcategories, 39 published and six archived (45 total), zero selling-enabled, Gifts #305 archived. All 11 optional English fields remain blank. All 39 shared-schema table fingerprints and the complete 507-file media fingerprint match the Phase 4 pre-migration backup. No pending migration operations and no original-data writes.
- PostgreSQL non-browser regression: **419 passed in 46.90 seconds**, including a new server-rendered test verifying localized footer, Home navigation, and story accessibility descriptions for all eight departments in both languages.
- JavaScript regression: 4 passed, 0 failed. JavaScript syntax verification passed.
- Browser: **81 collected**. New header geometry tests cover the requested widths and adjacent 639/640 and 1360/1361 transitions, resizing without reloading, visible selector, keyboard switching and preference persistence. New department geometry tests cover eight departments in both languages, mobile and desktop, reduced motion and disabled JavaScript. The existing eight reversible motion tests now run in both languages. Chrome failed at startup with TargetClosedError, SIGABRT and kill EPERM, before application assertions. Thus all eight department layouts and motion in the corrected build remain pending browser verification. The prior 67 owner-local passes precede these corrections.
- Localization: 896 Django + 50 Django JavaScript = 946 active translated messages, zero untranslated or fuzzy. Extraction, compilation, placeholder validation and compiled-catalog comparisons passed.
- Ruff lint/format, Django checks, migration consistency, production asset build and Git whitespace checks passed. Tailwind 4.3.5 build completed in 48 ms. Docker API denied access to the user's socket, so the final production image must be built by the owner locally.
- No new dependencies, migrations, media, or commercial content. No files staged or committed.

Run both owner-local verification commands after review:

```zsh
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
docker build -t awim-phase4-verification:local -f deploy/Dockerfile .
```

Targeted owner acceptance: resize the header in Persian and English, confirm language and search placement and hamburger keyboard behavior; switch languages and verify the footer logo and Home button; inspect all eight hero compositions at phone/tablet/desktop widths, and scroll forward and backward to confirm motion.

## Phase 4.3.1 — responsive header stabilization and regression corrections

Owner-local Phase 4.3 result: 79 passed, 2 failed of 81 in 132.54 seconds. The owner reported intermediate desktop wrapping and incorrect English component ordering. Phase 4.3 was rejected.

### Investigation and changes

The previous header placed all components individually in a flex container, allowed wrapping on mobile, and moved search to the end using order. Its desktop collapse was tied to a viewport threshold and not a reserved track for the complete controls group. The supplied screenshot shows wrapping inconsistent with the current source's desktop nowrap declaration; stale static assets are a possible contributing factor, but the exact screenshot viewport and served CSS were unavailable in this session. The prior tests did not check actual horizontal ordering or sweep intermediate widths.

The header now has a brand/navigation group, an independent flexible search track and an indivisible account/shopping group. Three non-wrapping grid tracks reserve at least 9rem for search, while the two intrinsic groups retain 44px controls and the existing brand sizes. On phones the explicit two-column grid spans search over row two. Direction follows document direction. CSS responsive navigation rules are consolidated in the existing AWIM stylesheet. The generated and AWIM CSS/JS URLs have new version identifiers to avoid stale layout assets. Existing categories menu access and the independent department navigation strip are retained.

The desktop breakpoint is set to the existing maximum header width (90rem / 1440px at the default font size), with compact mode below it to allow room for the longer EN links and authenticated controls. Language relocation is independent at 840px, allowing narrower devices to retain the usable search field. At 576px the compact brand/menu, three 44px shopping targets and 144px search minimum fit within the main grid; narrower phones use the intended second row. These thresholds are based on the layout constraints and require the owner-local browser width sweep for confirmation.

| Width | Navigation | Language | Search |
|---|---|---|---|
| 0–575px | Hamburger | Menu | Explicit second row |
| 576–839px | Hamburger | Menu | Main row |
| 840–1439px | Hamburger | Main row | Main row |
| 1440px and above | Full links plus categories menu | Main row | Main row |

The existing 1100px logout placement and 767px mobile bottom navigation remain. English uses LTR and Persian uses RTL under the same structural rules.

The failed language focus test resized an open menu across the language visibility transition, then called focus directly on the button without re-establishing the menu state after the return resize. The JS still used the older 1100px navigation reset threshold. The corrected breakpoint listeners close the menu and restore summary focus if a focused control becomes hidden, including when logout relocates. The regression uses actual Tab/Enter/Escape interactions, checks the hidden and visible selector states, and explicitly reopens the menu after resize. Exact timing of the earlier owner-local failure cannot be replayed because managed Chrome cannot launch.

The English hero failure measured artwork and copy in separate browser calls while the motion script could update header height through ResizeObserver and requestAnimationFrame. The 36.796875px reported difference is consistent with measurements spanning different layouts, but the owner output omitted the exact department and width and the managed browser cannot reproduce it. The mobile English grid now explicitly assigns artwork and copy to distinct rows and a single constrained column. The regression waits for the measured header height to match the live header, then obtains artwork, copy and frame geometry in one synchronous layout snapshot. The zero-overlap assertion is retained and failures identify department, width, language, JS state and grid metrics. No changes were made to media, Persian positioning, motion sequences or timing.

### Verification

- Focused browser command attempted: Chrome failed before the first assertion with TargetClosedError, SIGABRT and kill EPERM. The focused set contains six cases (two header and four hero). Full corrected browser suite: 81 collected; no corrected browser assertions executed locally. Browser measurement of the actual transition behavior and exact earlier hero case is still pending. The 79 owner-local passes apply to the previous implementation.
- Header regression now sweeps 320–1920px in 40px steps, includes the requested widths and nearby transition widths, resizes in both directions, checks an atomic layout snapshot, visual component order, row alignment, bounds, usable search width, keyboard navigation, search suggestions, and guest and authenticated populated badges. Real menu navigation and language persistence are exercised.
- All 419 PostgreSQL non-browser tests passed in 46.71s. Four JS regressions passed. JS syntax, Ruff lint/format (186 files), Django checks, migration consistency, translation checks (896 Django + 50 JS, 946 total), compiled-catalog equality, frontend build (Tailwind 4.3.5, 54ms), and Git whitespace checks passed.
- Original database: green_jewelry, cluster 7714222304223326245. The 39 shared-schema table fingerprints and complete 507-file media fingerprint match the existing Phase 4 pre-migration backup. Eight categories, zero subcategories, 39 published and six archived (45 total), zero selling-enabled, Gifts #305 archived, 11 optional English fields remain blank. No pending migration operations, database writes or new backups.
- Docker socket access denied. Build the final image only after focused owner-local browser verification succeeds.

Owner-local focused command:

```zsh
npm run build
uv run --locked pytest -q tests/browser/test_controlled.py -k 'test_awim_bilingual_header_resizing_and_localized_home or test_awim_department_hero_direction_and_brand' --browser chromium --browser-channel chrome --tb=short
```

After focused success:

```zsh
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
docker build -t awim-phase4-verification:local -f deploy/Dockerfile .
```

Targeted visual acceptance: resize both languages across 1440, 840 and 576px; confirm the main-row search precedes shopping controls and only search moves down on phones; test the menu by keyboard and change languages; inspect all eight English mobile heroes and confirm Persian appearance and motion remain intact.

Files changed in Phase 4.3.1: assets/css/store.css, static/awim/storefront/store.css, static/awim/storefront/interactive.css, static/storefront/buttons.css, static/storefront/store.js, templates/base.html, templates/components/header.html, tests/browser/test_controlled.py and this document.

## Phase 4.3.2 — targeted keyboard accessibility correction

Owner-local Phase 4.3.1 verification: Tailwind 4.3.5 built in 61ms. Focused Chrome suite ran in 26.54s with four department hero cases passed, two header cases failed and 75 deselected. The former English artwork overlap did not recur. Both header failures were at the second Tab sequence, line 2710 of the prior test, after resizing from 390px to 912px and back to 390px. The earlier diagnostic snapshots showed the collapsed main navigation and an inactive mobile language button.

### Root cause and correction

Source inspection identified a reproducible race: CSS visibility can reflect the new viewport before the queued media-query change callback runs. The previous callback unconditionally closed the menu and restored summary focus. If a keyboard activation reopened the native details menu after the viewport changed but before that callback ran, a delayed callback could close the newly opened menu. The same issue could occur when multiple breakpoint notifications were dispatched for a single resize. The test's previous Tab loop continued through unrelated controls when the menu closed.

The deterministic JavaScript regression simulates both notification orders. Substituting the old callback into the test in memory produces the expected failure (the menu is closed by the delayed notification); the corrected implementation passes. This establishes the source-level defect, although managed Chrome could not execute the precise owner-local failing sequence to independently confirm its causality.

The existing menu now reconciles its current responsive layout before the native summary activation toggles it. It records the synchronized layout and ignores duplicate or delayed notifications for that same layout. Genuine breakpoint transitions still close an open menu and return focus from hidden controls to the summary. Native Enter/Space activation, implicit expanded accessibility state on the details/summary pair, normal Tab order, Escape dismissal, outside-click handling and ordinary language POST submission remain in place. No additional focus trap or manual aria-expanded state is introduced. The storefront script URL version is updated.

The browser test retains the focus assertion and actual Tab, Enter, Space and Escape actions, records each Tab's active element and visibility, breakpoint notifications, native toggle state, language and viewport, and checks that mobile traversal never focuses a hidden desktop language control. It stops the traversal if the menu unexpectedly closes and reports the native event history. This does not rely on fixed delays or direct programmatic test focus. The responsive thresholds, header CSS and all department hero/motion assets and assertions are unchanged.

### Verification

- Focused browser suite attempted (six cases, 75 deselected); managed Chrome failed before its first assertion with TargetClosedError / SIGABRT / kill EPERM. The owner-local result remains pending for the corrected code. All 81 browser tests remain collected.
- JavaScript regression: five passed, zero failed, including the new responsive event-ordering regression. The controlled old-code reproduction failed the new regression as intended.
- Django system checks, migration consistency, Ruff lint/format (186 files), JavaScript syntax, translation checks (896 Django + 50 JS, 946 total), compiled-catalog equality, frontend asset build (Tailwind 4.3.5, 54ms), and Git whitespace checks passed.
- PostgreSQL non-browser regression: 419 passed in 47.88s.
- Original database: green_jewelry, cluster 7714222304223326245. All 39 shared-schema table fingerprints and the complete 507-file media fingerprint match the existing Phase 4 backup. Eight main categories, zero subcategories, 39 published and six archived (45 total), zero selling-enabled, Gifts #305 archived, 11 optional English fields remain blank. No pending migration operations and no original-data writes.

Exact touched paths: static/storefront/store.js, templates/base.html, tests/storefront-purchase.test.cjs, tests/browser/test_controlled.py and this document.

Run the focused owner-local suite first:

```zsh
uv run --locked pytest -q tests/browser/test_controlled.py -k 'test_awim_bilingual_header_resizing_and_localized_home or test_awim_department_hero_direction_and_brand' --browser chromium --browser-channel chrome --tb=short
```

Expected: six passed, 75 deselected. After successful focus verification, run the full suite and build the production image:

```zsh
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
docker build -t awim-phase4-verification:local -f deploy/Dockerfile .
```

## Phase 4.4 — final closure and commit preparation

**Implementation frozen; visual acceptance, complete regression verification and isolated production image runtime verification passed. Ready for scoped staging and separately authorized commit.**

The owner explicitly confirmed satisfaction with the corrected visual presentation after Phase 4.3.2. This accepts the responsive header, bilingual presentation, language selector placement, search placement, shopping control ordering and department hero presentation as a whole; no individual manual checklist results are inferred. The three grid zones and accepted breakpoints documented in Phase 4.3.1 remain unchanged. The English hero separation, localized footer assets, translated Home selector and responsive menu event-ordering fix are preserved. The new JS regression fails with the prior event handling and passes with the corrected implementation.

### Final verification matrix

| Check | Result | Evidence |
|---|---|---|
| PostgreSQL non-browser | 419 passed | Phase 4.3.2 managed verification (47.88s) |
| JavaScript | 5 passed | Phase 4.3.2 managed verification |
| Focused Chrome | 6 passed, 75 deselected in 17.19s | Owner-local |
| Complete Chrome | 81 passed in 158.13s | Owner-local |
| Complete-suite total | 505 successful executions, zero failures | 419 + 5 + 81; focused cases not counted twice |
| Translations | 946 translated (896 Django, 50 JS), zero untranslated/fuzzy | Compilation and verification passed |
| Ruff, Django checks, migration consistency, frontend assets, Git whitespace | Passed | Prior verified results; read-only Django/migration and whitespace checks repeated in closure |
| Visual acceptance | Passed | Explicit owner satisfaction |
| Production image build | Passed, 34/34 steps, 1.2s | Owner-local |
| Host-side production settings runtime assertions | Passed | Synthetic config, both languages, template/asset assertions and connections explicitly blocked |
| Image-only runtime and non-root assertion | Passed | Phase 4.5 owner-local runtime probe |

The owner-local Django 5.2.20 development server reported zero system-check issues. Homepage, product listing, sign-in and JS catalog returned HTTP 200. Language selection returned HTTP 302 followed by successful pages. Storefront JS version 432 loaded, as did Persian and Latin fonts. No full regression or image rebuild was repeated after the freeze.

### Production image

Existing tag: `awim-phase4-verification:local`. Owner verified frontend build, packaging and export. Image config SHA256 `bdf0ff78a960ff2f23697ed3f1e22674ffa443a330599f11b919a54cd0c18b45`; manifest list SHA256 `62b217a97d74aa2886685811809310501708cb839c0929508ec0ae3eb4fe70fa`. These identifiers are owner-supplied. Managed image inspect and runtime returned permission denied during Phase 4.4; the owner subsequently verified the existing image successfully in Phase 4.5. Preserve the existing image.

The following successfully executed owner-local command uses that image, no network/ports/volumes and synthetic configuration. It checks the container UID/GID, production settings, compiled catalogs, actual language resolution and JS mapping/fallback, template compilation and localized rendering, packaged brand assets, JS version and correction, generated CSS/HTMX/fonts, and no commercial activation. Any database connection attempt is explicitly forbidden using a patched backend connection method. The same application assertions passed on the host with only the container UID/GID assertion omitted.

```zsh
docker run --rm --pull=never --network none -i --entrypoint /app/.venv/bin/python \
  -e DJANGO_SETTINGS_MODULE=config.settings.production \
  -e DJANGO_SECRET_KEY=awim-isolated-runtime-secret-only \
  -e OTP_DIGEST_SECRET=awim-isolated-otp-secret-not-production \
  -e DJANGO_ALLOWED_HOSTS=localhost \
  -e POSTGRES_DB=awim_phase4_probe -e POSTGRES_USER=awim_phase4_probe \
  -e POSTGRES_HOST=127.0.0.1 -e POSTGRES_PASSWORD=isolated-not-used \
  awim-phase4-verification:local - <<'PY'
import json
import os
from pathlib import Path
from unittest.mock import patch
import django
from django.db.backends.base.base import BaseDatabaseWrapper

assert (os.geteuid(), os.getegid()) == (10001, 10001)
with patch.object(BaseDatabaseWrapper, "connect", side_effect=AssertionError("Unexpected database access")):
    django.setup()
    from django.conf import settings
    from django.db import connections
    from django.http import HttpResponse
    from django.template.loader import get_template
    from django.test import RequestFactory
    from django.utils.translation import gettext
    from django.views.i18n import JavaScriptCatalog
    from config.middleware import StorefrontLanguageMiddleware
    root = Path(settings.BASE_DIR)
    assert not settings.DEBUG and settings.LANGUAGE_COOKIE_SECURE
    assert settings.PAYMENT_MODE == "disabled" and not settings.PAYMENT_ALLOW_MOCK
    assert not settings.OTP_CONSOLE_SMS and not settings.ZARINPAL_NETWORK_ENABLED
    assert not settings.ZARINPAL_MERCHANT_ID and not settings.PUBLIC_INDEXING_ENABLED
    for domain in ("django", "djangojs"):
        assert (root / "locale/fa/LC_MESSAGES" / (domain + ".mo")).read_bytes()[:4] in (b"\xde\x12\x04\x95", b"\x95\x04\x12\xde")
    for name in ("base.html", "home.html", "catalog/list.html", "catalog/detail.html", "components/header.html", "components/footer.html", "components/language_selector.html", "components/awim_department_story.html"):
        get_template(name)
    base = (root / "templates/base.html").read_text()
    assert "storefront/store.js' %}?v=432" in base
    js = (root / "static/storefront/store.js").read_text()
    assert "syncMenuLayout" in js and 'summary.addEventListener("click", syncMenuLayout)' in js
    css = (root / "static/generated/store.css").read_text()
    assert ".site-nav" in css
    assert "htmx" in (root / "static/generated/htmx.min.js").read_text()
    for lang in ("arabic", "latin"):
        assert (root / f"static/generated/vazirmatn-{lang}-wght-normal.woff2").read_bytes()[:4] == b"wOF2"
    def probe(request):
        lang = request.LANGUAGE_CODE
        assert gettext("Access denied") == ("دسترسی مجاز نیست" if lang == "fa" else "Access denied")
        footer = get_template("components/footer.html").render({})
        assert f"horizontal-{lang}-dark.svg" in footer
        assert "<svg" in (root / f"static/awim/brand/logos/horizontal-{lang}-dark.svg").read_text()
        selector = get_template("components/language_selector.html").render({"request": request, "csrf_token": "synthetic-probe"})
        assert f'value="{lang}" lang="{lang}"' in selector
        assert selector.split(f'value="{lang}" lang="{lang}"', 1)[1].split(">", 1)[0].endswith('aria-pressed="true"')
        catalog = JavaScriptCatalog.as_view()(request)
        data = catalog.content.decode()
        assert catalog.status_code == 200 and "django.gettext" in data
        marker = "const newcatalog = "
        messages = json.JSONDecoder().raw_decode(data.split(marker, 1)[1])[0] if marker in data else {}
        assert messages.get("Recent searches", "Recent searches") == ("جستجوهای اخیر" if lang == "fa" else "Recent searches")
        assert "return msgid" in data
        return HttpResponse(lang)
    for lang in ("fa", "en"):
        request = RequestFactory().get("/translations/javascript/")
        request.admin_context = False
        if lang == "en":
            request.COOKIES[settings.LANGUAGE_COOKIE_NAME] = lang
        response = StorefrontLanguageMiddleware(probe)(request)
        assert response.content.decode() == lang and response["Content-Language"] == lang
    assert all(connection.connection is None for connection in connections.all())
print("PASS: non-root image, production settings, bilingual catalogs/templates, brand and generated assets, no DB connection or commercial activation")
PY
```

### JavaScript translation requests

The catalog script is included once in `templates/base.html`. The catalog endpoint uses Django JavaScriptCatalog with the explicit language-cookie middleware; the storefront private-response middleware sets no-store and Vary Cookie/HX-Request. Ordinary page navigation and language POST redirects load a fresh document/catalog; multiple rapid navigations can therefore make several requests in the same second. HTMX listing/review fragments and the boosted shopping forms swap result regions or select #main, leaving the base script outside the replacement. No second application catalog inclusion or explicit JavaScript refetch was found. The logs alone cannot identify each request initiator. Repeated document navigation is expected; no confirmed duplicate-load or functional defect warrants frozen code changes.

### Final database and migration audit

Read-only verification matched the original `green_jewelry` cluster `7714222304223326245` and the existing Phase 4 backup `/Users/saman/awim-phase4-backup.hBiIMOIk` across all 39 covered business tables and the complete 507-file media tree using the shared-schema projection. The original Compose project and volume were previously owner-verified as `greenjewelry-onlineshopproject` and `greenjewelry-onlineshopproject_postgres_data`; managed Docker access prevents fresh mount inspection. No new backup or database writes.

| Record | Actual |
|---|---:|
| Main departments | 8 |
| Subcategories | 0 |
| Published / archived / total products | 39 / 6 / 45 |
| Selling-enabled products | 0 |
| Orders / order items / reservations / payment attempts | 17 / 18 / 18 / 16 |
| Reviews / revisions / moderation records / replies | 3 / 3 / 9 / 1 |
| Media files | 507 |

Gifts product #305 remains archived. Eleven optional English fields are present and all remain blank. The historical Persian/business-data projection is identical. Catalog.0008 is applied once; no migrations are pending and model consistency reports no changes. The migration depends on catalog.0007_alter_additionalcategory_options_and_more, has exactly eleven AddField operations (blank optional English text fields), and contains no destructive, RunPython or commercial-data transformations. There are no additional migrations in the proposed scope.

Current SHA-256 of `apps/catalog/migrations/0008_attribute_name_en_attributevalue_name_en_and_more.py`: `f7f607b87853e8494b49d635107a89755775b1bc1de101c411c8a91a2666bb02`. This is a closure-time checksum; no historical checksum comparison is claimed.

### Final repository audit and commit preparation

Repository root and branch confirmed: feature/v2-motion-marketplace at `530433e79d9c98870fc7d32ebad5fc926943a491`; main remains `730d7d174b148bf0b322b9af7edc6410efacf35d`, tags v1.0.0 and v1.0.1 remain. The exact documented inventory matched the current working tree: 49 modified, three new, zero deleted. The four historical audit files are preserved and excluded. No staged changes, unexpected paths, lockfile changes, environment files, private-key/provider-token/credential-URL signatures or unintended credential literals in the proposed added content. Generated build output is ignored; the compiled Django catalog is intentionally included. Synthetic verification credentials in this documentation are identified as dummy configuration.

An exact 52-path manifest is available at `/tmp/awim-phase-4-commit-paths.txt`. After the owner separately authorizes closure, from the repository root:

```zsh
git add --pathspec-from-file=/tmp/awim-phase-4-commit-paths.txt
cmp <(LC_ALL=C sort /tmp/awim-phase-4-commit-paths.txt) <(git diff --cached --name-only | LC_ALL=C sort)
git diff --cached --name-status | awk '{n[$1]++} END {print "Modified:",n["M"]+0,"Added:",n["A"]+0,"Deleted:",n["D"]+0,"Total:",NR; exit !(n["M"]==49 && n["A"]==3 && NR==52)}'
git diff --cached --check
git diff --cached --stat
git commit -m "Implement AWIM bilingual storefront and final commercial readiness"
git log -1 --oneline
git diff-tree --no-commit-id --name-status -r HEAD
git status --short
```

No staging or commit performed. Phase 5 remains separately authorized future work: Kavenegar SMS, Zarinpal payment and commercial shipping configuration, followed by manual commercial products, production deployment and Torob onboarding. The long-term advanced roadmap stays deferred. All Phase 4 technical verification gates are now satisfied; commercial provider activation and launch prerequisites remain outside Phase 4.

## Phase 4.5 — final runtime confirmation

On 2026-12-20 the owner supplied the successful runtime terminal result: `PASS: production image runtime verification`. The previously built image `awim-phase4-verification:local` was used without rebuilding. The owner-local image inspect returned `sha256:62b217a97d74aa2886685811809310501708cb839c0929508ec0ae3eb4fe70fa`, matching the build's reported manifest list digest. The reported configuration digest remains `sha256:bdf0ff78a960ff2f23697ed3f1e22674ffa443a330599f11b919a54cd0c18b45`.

All isolated runtime assertions passed: non-root UID/GID 10001, production Django initialization, compiled Persian catalogs, Persian and English server and JavaScript translation behavior, bilingual templates and localized brand assets, storefront JavaScript version 432 and responsive navigation correction, generated CSS and HTMX, Persian and Latin fonts, disabled commercial payments, console SMS and public indexing, no database connections, and networking disabled. This verifies the isolated packaged application runtime. Full production deployment rehearsal and external service activation remain future phases.

Owner visual acceptance is complete. All 505 complete-suite regression executions (419 PostgreSQL, 81 Chrome, five JavaScript) passed with zero outstanding failures. The Phase 4.4 read-only audit verified all 39 covered business-table fingerprints and the complete 507-file media fingerprint against the approved backup, with catalog.0008 applied and no pending migrations. These results remain the final preservation evidence; Phase 4.5 is documentation-only, with no business-data or media writes, application source changes, dependency changes or migrations.

The owner-local manifest check passed, and the closure audit independently confirmed the exact 52 unique intended paths, 49 modified and three new, zero deleted; the four unrelated historical audit files are preserved and excluded. The branch and baseline remain verified, and the index is empty. Final whitespace check passed. The earlier complete suites, image build, runtime probe and database backup/migration were not repeated.

**Phase 4 technical verification is complete, with zero outstanding technical blockers. Ready for scoped staging and commit after explicit owner authorization.** No staging, commit, push, merge, deployment, release-tag modification or Phase 5 work has occurred.

## Proposed repository scope

49 modified, 3 new, zero deleted; 52 total proposed files. Phase 4.3.2 adds tests/storefront-purchase.test.cjs to the previous 51-file scope. Four historical audit outputs remain untracked and excluded.

- `AGENTS.md`
- `README.md`
- `apps/accounts/views.py`
- `apps/cart/views.py`
- `apps/catalog/admin.py`
- `apps/catalog/department_stories.py`
- `apps/catalog/migrations/0008_attribute_name_en_attributevalue_name_en_and_more.py`
- `apps/catalog/models.py`
- `apps/catalog/search.py`
- `apps/catalog/seo.py`
- `apps/catalog/templatetags/storefront.py`
- `apps/catalog/views.py`
- `apps/orders/dates.py`
- `apps/orders/views.py`
- `assets/css/store.css`
- `config/middleware.py`
- `config/settings/base.py`
- `config/settings/production.py`
- `config/urls.py`
- `docs/awim/phase-4.md`
- `locale/fa/LC_MESSAGES/django.mo`
- `locale/fa/LC_MESSAGES/django.po`
- `scripts/verification/fingerprint.py`
- `static/accounts/countdown.js`
- `static/awim/storefront/interactive.css`
- `static/awim/storefront/store.css`
- `static/storefront/buttons.css`
- `static/storefront/shopping.css`
- `static/storefront/store.js`
- `templates/500.html`
- `templates/base.html`
- `templates/catalog/compare.html`
- `templates/catalog/detail.html`
- `templates/catalog/list.html`
- `templates/catalog/quick.html`
- `templates/catalog/quick_panel.html`
- `templates/components/checkout_stepper.html`
- `templates/components/confirm_dialog.html`
- `templates/components/footer.html`
- `templates/components/header.html`
- `templates/components/language_selector.html`
- `templates/components/product_card.html`
- `templates/components/toasts.html`
- `templates/home.html`
- `templates/reviews/form.html`
- `tests/browser/test_controlled.py`
- `tests/storefront-purchase.test.cjs`
- `tests/test_catalog_product_admin.py`
- `tests/test_i18n.py`
- `tests/test_payments.py`
- `tests/test_reviews.py`
- `tests/test_shopping.py`
