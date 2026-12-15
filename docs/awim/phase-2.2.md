# AWIM Phase 2.2

## Historical record for Stages A–C

The working tree contains the new homepage, eight public department destinations, and the Home and Kitchen reference scene. Owner visual acceptance is pending. Stage D and Phase 3 remain gated.

## Implementation and catalog

- `apps/catalog/departments.py`, catalog URLs and listing views define the eight public department identities and use the existing product query, variants, filters, pagination, and offers. The homepage, header submenu and department filter use those same identities.
- `templates/home.html`, `templates/components/awim_symbol.html`, `templates/components/awim_home_department.html` and `static/awim/storefront/interactive.{css,js}` implement the layered hero, editorial department discovery, approved four-blade logo, and separately movable vacuum layers.
- npm could not resolve the GSAP registry host. The requestAnimationFrame fallback computes progress directly from scroll position using geometry cached until resize, fonts, or HTMX updates. CSS controls transforms. Normal links, forms, and reduced-motion behavior work without the timelines.
- `catalog.0005` is an additive data migration for an AWIM Home and Kitchen category and six children. It preserves conflicting existing slugs and existing assignments. Apply it locally before reviewing the subcategory links. Existing demo products still appear in the parent department and retain their noncommercial status.
- The Jewelry route groups the existing active `rings`, `necklaces`, `bracelets`, `earrings`, `sets`, `anklets`, and `accessories` categories. Their original URLs and product assignments remain in place. No permanent deletion is proposed. Direct PostgreSQL reads were denied, so dependency counts and additional remapping candidates are unverified.

## Artwork

All new files in `static/awim/storefront/motion/` are original ImageGen artwork derived from a 1,448 × 1,086 transparent atlas. The master is retained under the ignored `generated_images/` directory. Delivery WebPs retain transparency.

| Asset | Dimensions | Delivery size |
| --- | --- | --- |
| Headphones | 424 × 406 and 330 × 316 | 32.7 and 21.5 kB |
| Sneaker | 507 × 281 and 330 × 183 | 34.3 and 16.4 kB |
| Perfume | 319 × 376 | 24.2 kB |
| Vacuum motor, tube, floor head | 490 × 1,086 aligned canvas each | 53.2 kB total |

Hero assets are below the brief's preferred source resolution. The eight discovery tiles retain the Phase 2.1 cutouts. Higher-resolution replacements should use single isolated packshots, with matched softbox lighting and clean alpha. For the vacuum, use a 2,400–3,200 px assembled master with a visible motor-to-tube coupling and head hinge. Export parts on the same full-resolution canvas and preserve the original joints. For discovery, use one distinct hero product per department and a consistent studio lighting direction. The remaining seven motion-specific experiences are Stage D work.

## Verification

- Ruff lint and formatting, Django checks, Tailwind production build, JavaScript syntax, and Git whitespace checks passed. Django detected no missing model migrations. Its migration-history probe was blocked by the direct PostgreSQL connection restriction.
- The in-app browser loaded the live homepage and Home and Kitchen at 1,280 × 720 and 390 × 844. It showed all eight department links, the existing Home catalog with 20 noncommercial entries, the logo opening, and the vacuum separating at about 41% scroll. Homepage scroll progress returned to zero on reverse scroll. Mobile homepage width matched its scroll width. Browser screenshots were captured in the session.
- The PostgreSQL regression run stopped in fixture setup because managed shell access to port 5432 was denied. Docker socket access was also denied. Playwright's bundled Chromium was missing, and launching installed Chrome from the managed shell exited before a page opened. The full viewport matrix, touch and keyboard regression, subcategory capture, recording, and performance measurements are pending.

## Historical owner-local verification for Stages A–C

Use the existing development database and volume from the AWIM checkout:

```sh
docker compose up -d --wait db
uv run --locked python manage.py migrate --plan --settings=config.settings.development
uv run --locked python manage.py migrate catalog 0005 --settings=config.settings.development
npm run build
uv run --locked python manage.py runserver 127.0.0.1:8000 --settings=config.settings.development
```

Open `/` and `/department/home/`. Scroll down and back up slowly, stopping at each quarter of the sequence, and verify that the logo and vacuum return to their resting alignment. Check discovery and Home subcategory links at mobile and desktop widths. In a separate terminal:

```sh
uv run --locked playwright install chromium
uv run --locked pytest -q tests/test_foundation.py tests/test_storefront.py tests/test_awim_demo.py
uv run --locked pytest -q tests/browser/test_controlled.py -k 'awim_homepage or awim_motion'
```

## Stage D.6 scroll scenes

All eight departments have four transparent WebP poses, with the same scene rendered on the homepage and the department page. Department selection decodes the first responsive image before replacing the hero. The selection updates the homepage URL fragment in place. The scroll renderer keeps one shared backdrop and blends adjacent poses over a short portion of the scroll range. Jewelry adds a continuous transform from the packshot toward the first hand pose and softens the cropped wrist edges.

The 64 delivery files total 3.36 MB across all departments and both sizes. Each active scene requests one size per pose. Desktop exports are 627–768 px square and mobile exports are 480 px square. Sources are generated concept artwork. Jewelry, electronics, fashion, home, and bags use the new Stage D.6 sheets. Beauty, gifts, and sports use the existing generated sheets. Four poses provide limited motion detail, and the source resolution falls below the requested 2,400–3,200 px master range.

In the live in-app browser, all eight homepage selections loaded at 1,440 × 900 and 390 × 844. All four poses per selection decoded at the appropriate size, and the page had no horizontal overflow. Jewelry advanced to the final pose and reversed to its initial pose at both widths. The automated Playwright suite was blocked because installed Chrome closed during launch. To rerun it in a regular local terminal:

```sh
uv run --locked playwright install chromium
uv run --locked pytest -q tests/browser/test_controlled.py -k 'awim_homepage or awim_motion or awim_rapid'
```


## Stage D.7 current implementation

Stage D.7 adds eight dedicated category packshots, the RTL mobile discovery grid, the curated demo command, and transparent browser favicons. The historical commands above describe an earlier deliverable. Use the Stage D.7 commands below for the current catalog. The Stage D.6 four-pose heroes still have 627–768 px desktop art. Higher-resolution hero masters, full motion performance measurements, and complete reverse-scroll verification remain open.

### Discovery artwork and favicon

All former discovery cutouts were 384 × 384. The independent generated packshots are documented below. Every exported cover uses transparent WebP and the tile-level CSS drop shadow was removed. The running shoe uses a new original packshot with no ground ellipse. The supplied retailer imagery informed the brief. The delivered covers and demo images use AWIM-generated concept artwork.

| Department | Source | Desktop WebP | Mobile WebP |
| --- | --- | --- | --- |
| Electronics | 1254 × 1254 | 960 × 720 | 480 × 360 |
| Fashion | 1254 × 1254 | 960 × 720 | 480 × 360 |
| Jewelry | 1254 × 1254 | 960 × 720 | 480 × 360 |
| Beauty | 1254 × 1254 | 960 × 720 | 480 × 360 |
| Home and Kitchen | 1752 × 897 | 960 × 540 | 480 × 270 |
| Sports and Travel | 1254 × 1254 | 960 × 720 | 480 × 360 |
| Bags and Shoes | 1254 × 1254 | 960 × 720 | 480 × 360 |
| Gifts and Lifestyle | 1774 × 887 | 960 × 540 | 480 × 270 |

Mobile DOM and keyboard order follow the visual RTL grid. Home and Kitchen spans the first row, Electronics and Fashion pair on row two, Jewelry and Beauty on row three, Sports and Bags on row four, and Gifts spans the final row. Tablet and desktop use the editorial two-tile opening and two three-tile rows. The live browser verified no horizontal overflow at 320, 375, 390, 430, 768, 1024, 1440, and 1920 px. At the four mobile widths the tile geometry confirmed all three equal pairs and both full-width rows. Desktop and mobile visuals were captured in the browser session.

The browser SVG reuses the Dynamic World path geometry with navy for light mode and lime for dark mode. The transparent PNGs and ICO use navy. Pixel-level tests decode 16, 32, and 48 px exports and confirm the alpha range. Native light and dark browser tab chrome was not verified. The favicon generator and cache-versioned base links were updated.

### Curated assortment and provenance

The [historical concept manifest](stage-d7-concept-research.json) records the source links, artwork provenance, identifiers, displayed visual attributes, research date and outstanding verification for all 40 entries. Sources are comparative product benchmarks and category references. The demonstration objects are AWIM concepts. There are no verified exact-model technical claims, licensed exact-model photographs or verified Iranian market prices. The fallback 100,000 Toman value is explicitly a demo placeholder and stock is zero. Every concept has a dedicated cover. Seven reuse an existing matching detail photograph from the original AWIM studio family. The rest currently have a single view. Additional angles and full commercial image clearance are pending.

| Department | Five curated products |
| --- | --- |
| Electronics | هدفون دورگوشی سرمه‌ای، گوشی هوشمند خاکستری، ساعت هوشمند سرمه‌ای، پاوربانک جیبی سرمه‌ای، هندزفری بی‌سیم سرمه‌ای |
| Fashion | کت شتری یقه‌دار، پیراهن دکمه‌دار شیری، شلوار جین راسته نیلی، پلیور بافت کرم، پیراهن زنانه زغالی |
| Jewelry | انگشتر نگین سبز چهارگوش، گردنبند آویز سبز، دستبند النگویی نگین سبز، گوشواره میخی نگین سبز، نیم‌ست آویز و گوشواره سبز |
| Beauty | عطر با بطری شیشه‌ای کهربایی، پاک‌کننده صورت پمپی، مرطوب‌کننده کاسه‌ای، ضدآفتاب با بسته‌بندی تیوپی، شامپو با بطری زیتونی |
| Home and Kitchen | جاروبرقی ایستاده شارژی، جاروبرقی رباتیک گرد، اسپرسوساز رومیزی، مجموعه ظروف پخت‌وپز دردار، کتری برقی بدنه کرم |
| Sports and Travel | کفش دویدن نارنجی، زیرانداز تمرین زغالی، مجموعه کش تمرین حلقه‌ای، بطری ورزشی سبزآبی، کوله‌پشتی طبیعت‌گردی سرمه‌ای |
| Bags and Shoes | کیف دستی عسلی دسته‌دار، کوله‌پشتی برزنتی قهوه‌ای، کفش روزمره بندی شیری، کفش رسمی آکسفورد مشکی، چمدان سخت چرخ‌دار گرافیتی |
| Gifts and Lifestyle | جعبه هدیه سبز روبان‌دار، ست دفتر کرم و قلم طلایی، شمع دکوراتیو در ظرف کهربایی، ماگ سرامیکی شیری، جامدادی رومیزی چوبی |


### Historical D.7 catalog curation and local rollout

The [development dry-run transcript](stage-d7-catalog-dry-run.txt) enumerates the exact 260 archive candidates and reports 40 planned additions and zero existing curated entries. The development database has 160 previous AWIM demo records and 100 legacy Green Jewelry demo records. The query also found two non-demo products. The demo records have 356 variants, 455 images, 76 discounts and three reviews. Archival changes product visibility while retaining the rows and their historical references. Tests verified a referenced demo product and its wishlist link survived archival. Test imports created five per department, served all 40 detail pages, and repeated cleanly without duplicates. Dry-run changed neither records nor stored media.

The commands for applying the D.7 fictional catalog are superseded by Stage D.8. The original fixture remains explicit for historical tests.

The development database received the dry-run only. PostgreSQL non-browser regression, Ruff lint and format, Django checks, migration consistency, JS syntax, frontend production build and Git whitespace checks passed in the managed session. The managed Playwright run stopped during installed Chrome launch with `TargetClosedError`. Run the following in a regular local terminal:

```sh
uv run --locked pytest -q tests/browser/test_controlled.py --browser-channel=chrome -k 'awim_homepage or awim_motion or awim_rapid'
```

## Stage D.8 current implementation

### Replacement catalog and research

The [D.8 manifest](curated-catalog-research.json) is deliberately incomplete and rejected by validation. The [research notes](stage-d8-candidate-research.json) record 12 candidates, including Sony WH-CH520, Samsung Galaxy Buds FE SM-R400, Cinere cleanser 6260374026950 and De'Longhi EC685. Comparison listings and price ranges are flagged. The verified source for one Galaxy Buds FE photo is Gannu03 on Wikimedia Commons, CC BY-SA 4.0. Matching the configuration and supplying the local photo with attribution remain pending. A cleared assortment of 40 genuine products has not been produced. Links from other retailers and manufacturers are evidence of research only. No retailer gallery was copied. The 40-entry D.7 fictional assortment remains in the historical manifest and is excluded from the normal import.

The existing command now requires a manifest with five distinct identities per department, Iranian product and observed price evidence, explicit Rial or Toman normalization, specifications, genuine local photos with recorded permissions, and a description. Fewer than three photos require a documented gallery limitation. Pricing is labeled as an Iranian market reference, with selling disabled and zero stock. Schema validation checks the presence and consistency of evidence. A reviewer must independently confirm its accuracy and photo rights before approval.

### Read-only development audit

The [exact plan](stage-d8-cleanup-audit.txt) identifies 260 old demo products, with 254 eligible for deletion and six that would be archived to preserve historical records. Their associated records include 356 variants, 455 images, 76 discounts and three reviews. No D.7 concepts were found in the development database.

| Protected demo product | Order items | Reservations | Reviews |
| --- | ---: | ---: | ---: |
| `demo-accessories-09` | 1 | 1 | 0 |
| `demo-accessories-10` | 7 | 7 | 2 |
| `demo-earrings-19` | 1 | 1 | 0 |
| `demo-necklaces-19` | 4 | 4 | 1 |
| `demo-necklaces-20` | 3 | 3 | 0 |
| `demo-rings-13` | 1 | 1 | 0 |

Two products fall outside the cleanup. **BangleBright** is public and blocks the exact 40-product replacement until separately resolved by the owner. **BangleShell** is a draft and stays outside the replacement. Both have one variant and one image. The replacement reuses the catalog deletion service and retains physical media, including files shared with other products. Automatic orphan-file removal is deferred. This avoids applying an unreviewed purge and preserves a recovery copy.

### Backup and rollout

The development database has catalog `0005` and `0006` pending. Neither migration nor any replacement or cleanup was executed. Use an owner terminal with Docker socket access. Stop development writes during backup and replacement. The backup commands below are prepared but were not executed here because the managed session could not access the Docker socket. Verify a restore in a separate disposable PostgreSQL instance before proceeding.

```sh
umask 077
AWIM_BACKUP_DIR=$(mktemp -d "$HOME/awim-d8-backup.XXXXXXXX")
docker compose exec -T db sh -c 'pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$AWIM_BACKUP_DIR/catalog.dump"
test -s "$AWIM_BACKUP_DIR/catalog.dump" && docker compose exec -T db pg_restore --list < "$AWIM_BACKUP_DIR/catalog.dump"
tar -czf "$AWIM_BACKUP_DIR/media.tar.gz" media
tar -tzf "$AWIM_BACKUP_DIR/media.tar.gz"

uv run --locked python manage.py showmigrations catalog --settings=config.settings.development
uv run --locked python manage.py load_awim_demo --inspect-cleanup --settings=config.settings.development
uv run --locked python manage.py migrate catalog --plan --settings=config.settings.development
```

Only after backup verification, a fully reviewed 40-product manifest, and an owner decision on BangleBright, apply the migrations and run a manifest dry-run. Use the confirmation flag only after explicit owner approval for the resulting plan.

```sh
uv run --locked python manage.py migrate catalog --settings=config.settings.development
uv run --locked python manage.py load_awim_demo --replacement-manifest docs/awim/curated-catalog-research.json --dry-run --settings=config.settings.development
uv run --locked python manage.py load_awim_demo --replacement-manifest docs/awim/curated-catalog-research.json --confirm-replacement --settings=config.settings.development
```

### Engineering verification

The isolated PostgreSQL tests exercised a complete synthetic input to verify the transaction, 40 public products, idempotency, confirmation, dry-run, placeholder rejection, protected references, shared media, and rollback on a storage failure. Synthetic inputs exist only in the tests. The full PostgreSQL non-browser suite passed 393 tests. Ruff, Django checks, migration consistency, JS syntax, frontend production build and Git whitespace checks passed. Browser verification and native favicon chrome remain separate from the catalog checks. Stage D.6 resolution, frame-count, motion performance, and comprehensive reverse-scroll coverage remain open.

### Campaign styling and live verification

Reviewed the eight four-pose experience sets, desktop and mobile delivery, eight discovery covers, legacy category images, public campaign packshots, demo thumbnails and the two manual bangle covers. The Beauty discovery cover already showed only the perfume bottle. The editing target was the model in the Beauty hero. Electronics and Sports showed men. The Jewelry hero shows the ring and hands. The legacy anklet image now shows opaque trouser cuffs above the anklet. The two manual bangle covers are marked illustrations, so neither qualifies as genuine catalog photography. BangleBright also has one order-item and one reservation reference.

| Scene | Wardrobe edit |
| --- | --- |
| Beauty | Plum headscarf and opaque long-sleeved blouse. Amber bottle and wrist application across four poses. |
| Fashion | Taupe headscarf and high-neck ivory base under the camel jacket. |
| Home and Kitchen | Sage headscarf, wrist-length ivory sleeves and full-length trousers while using the stick vacuum. |
| Bags and Shoes | Taupe headscarf and opaque ivory blouse while reaching for and carrying the cognac handbag. |
| Gifts and Lifestyle | Sage headscarf and opaque ivory top while opening the emerald gift box. |

Forty transparent desktop/mobile WebPs were exported for the five scenes. In the live in-app browser, each scene decoded all four motion poses at 1,440 × 900 and 390 × 844, reached its final pose, and returned to its first pose with no horizontal overflow. Beauty was captured in the session at desktop and mobile widths, with representative screenshots for the other scenes. The separate installed Chrome Playwright run failed during launch. Run it in the owner terminal using the installed browser:

```sh
uv run --locked pytest -q tests/browser/test_controlled.py --browser-channel=chrome -k 'awim_homepage or awim_motion or awim_rapid'
```

## Stage D.10 development replacement

The owner accepted the D.8 campaign styling and motion. The development assortment and flat jewelry flow were implemented and verified using isolated PostgreSQL and a live local browser. The original database is untouched because a readable backup could not be made from the managed session. Use the [D.10 rollout report](stage-d10-rollout.md) for before-and-after counts, demand and photo coverage, and the original-project backup, migration and import commands. The D.8 and D.9 rollout commands above are historical.

## Stage E closure verification

**Phase 2.2 is accepted and ready for commit approval.** The owner passed all ten manual checks on the original development storefront: homepage appearance and motion, five products in each department, development imagery, Persian descriptions, eight admin categories, product creation and editing, individual deletion, bulk deletion, deletion cancellation, and mobile layout.

AWIM uses Django server-rendered storefront templates, eight flat departments, a homepage department selector, and scroll-driven scenes with responsive desktop/mobile WebP artwork. The product admin supports individual and bulk deletion with explicit confirmation and a cancellation link. Historical order items and inventory reservations retain their original variant identity snapshots after eligible catalog deletions. Orders, payments and review evidence are preserved; unresolved commercial obligations protect their related products.

D.12.2 applied catalog migrations 0005 and 0006 through the earlier rollout and applied orders 0003 and reviews 0007, deleted 43 obsolete categories and two eligible archived products, and imported 40 products. The Stage E read-only check on the original green_jewelry database confirmed eight main categories, zero subcategories, Jewelry record 13, five archived products and zero purchasable products. The one-argument PostgreSQL call to gj_catalog_order_detachable works, and no migrations are pending.

The Stage E audit found **39 public products and 44 total parent products**. Gifts has four public products; each other department has five. The admin deletion audit identifies product 304, AWIM-REAL-SHIRAZ-PENHOLDER001, as deleted after the rollout. Its approved manifest entry and artwork remain available. No database changes were made to restore it during Stage E. Archived products 19, 20, 53, 100 and 102 remain protected by unresolved commercial obligations.

Read-only checks found 17 orders, 18 order items, 18 reservations, 16 payment attempts, three reviews and nine moderation-history records. Two order items and two reservations retain historical variant IDs after detachment. Live HTTP verified the homepage, department motion markup, all-products page, search, guest cart and account entry, and the 39 available details, Persian descriptions and image responses. Read-only Django admin checks covered eight category rows, add/edit category choices and protected deletion cancellation. Authenticated order-history interaction, destructive admin actions and visual mobile interaction were outside the read-only live rerun. The owner acceptance and prior rollout are recorded separately.

### Regression results

- Isolated PostgreSQL non-browser suite passed 400 tests. An initial parallel launch shared a default test database; the authoritative rerun used a dedicated test database for each suite.
- Managed Chrome attempt reported one non-launch case passed and 63 Chrome startup errors. The Chrome regression requires this owner-local run from the project root:

  ```sh
  uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
  ```

- Existing JavaScript suite passed three tests. JavaScript syntax, Ruff lint and formatting verification, Django checks, migration consistency, production assets, Git whitespace, uv lock and npm offline dry-run consistency passed.

### Reproduction and proposed commit

On a disposable development database, apply the migrations, build the assets with npm, then follow the category inspection/consolidation and flat-market development import in the [rollout guide](stage-d12-1-rollout.md). Use the [validated manifest](stage-d12-1-development-catalog.json) and the original source images under static/awim/storefront/development. All 40 manifest entries validated and all 39 present media covers matched their source files byte for byte. The import reproduces the intended 40-product baseline and its images without committing the local media directory.

Proposed scope includes application source, catalog and history migrations, templates, CSS and JavaScript, the brand and campaign assets, development illustrations, catalog manifests and commands, tests and documentation. The storefront inventory includes 16 campaign assets, 16 department covers, 25 curated assets, 32 demo assets, 40 development product illustrations, 64 experience images, 40 motion assets, and four CSS/JS files, plus existing brand changes. Earlier catalog fixtures and their assets support legacy commands and regression tests. Package manifests and lockfiles have no changes. Exclude local environment files, media, database and backup data, customer and payment data, temporary screenshots and logs, generated build outputs, caches, virtual environments and node_modules. Keep the four local dry-run/audit text outputs out of the proposed commit; their summary documentation remains in scope.

The imagery is approved for development presentation. Genuine commercial product photography clearance is outstanding. The assortment is provisional, with no independent verification that all forty products are Iranian bestsellers. Unverified prices remain pending, selling remains disabled, and commercial activation requires separate authorization.

Suggested commit message: `Implement AWIM interactive storefront and flat merchandise catalog`. The owner-local Chrome regression passed after the Stage E.2 correction. The proposed development commit is ready for owner approval. No staging, commit, push or merge was performed.


### Stage E.1 catalog restoration

Restored the deleted Gifts penholder, AWIM-REAL-SHIRAZ-PENHOLDER001, as product 305 on the original development database. The operation matched the deletion audit and checked for order history and competing SKU assignments. It reactivated this SKU for the same product under the SKU allocation lock, then used the existing manifest validation and catalog creation workflow. The approved artwork, descriptions, specifications and pending price are preserved. A second run found the same record and created no duplicate. The operation verified that every other product row retained its existing values.

The original database now has eight main categories, zero subcategories, 40 public products with five per department, five archived legacy products, 45 total parent products and zero purchasable products. The restored detail page and primary WebP returned HTTP 200. The served image matched the approved source byte for byte.

### Stage E.2 final verification

The rapid-selection and history regression now uses a regular Python callback to collect delayed Playwright routes. The correction preserves the request delay, cleanup and assertions.

The owner ran the full Chrome suite with the command above and reported **64 passed in 95.77 seconds**. The previously reported 400 PostgreSQL non-browser tests and three JavaScript tests bring the total to 467 successful executions across the three suites. All ten owner acceptance checks passed and there are zero outstanding test failures.

Final read-only verification confirmed all Stage E.1 counts and identities on the original development database, including Jewelry parent 13 and restored Gifts product 305. No migrations are pending. The database contains 17 orders, 18 order items, 18 reservations, 16 payment attempts, three reviews and nine moderation-history records. Two order items and two reservations retain their historical variant IDs after detachment.

The development implementation is ready for the proposed commit. Commercial activation requires separate authorization under the limitations documented above.
