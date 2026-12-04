# Phase 4.1 — editorial storefront refinement

Owner approval authorizes implementation, not formal acceptance.

## Implementation

Ivory #F7F5EF, sage #E6EEE5, forest #234638, gold #C2A36B and earth #4D4730 complement the existing brand colors. The split hero uses original photographic artwork; category cards use seven category photographs with a generic editorial fallback. Header uses local SVG markup, native disclosure navigation and disabled future-phase icons. White product cards, responsive four/three/two-column lists, vertical/horizontal detail thumbnails, bounded quantity controls and a sage footer retain SSR and GET fallbacks. HTMX 2.0.8 was already pinned and installed; the build now copies it and the base template loads it locally.

The original historical CSS failure was not reproduced. The existing generated stylesheet was found and successfully rebuilt. Browser computed styles established the new stylesheet was active. Raw generation outputs are ignored; optimized WebP artwork is deliberately tracked.

## Asset provenance

All WebP files under static/storefront/photos are original generated demonstration artwork, created for this project on 2026-12-03. No third-party screenshots or logos were copied. hero.webp is a hand with gold jewelry on sage silk and travertine (1440×960); the seven category WebPs plus editorial.webp and editorial-detail.webp are cropped from a generated nine-cell contact sheet (approximately 418×418 each). They are illustrations, not verified product photography. The legacy SHA-256 list contains only deterministic hashes of the original demo generator, not owner file names or data. Exact legacy illustrations may show a visibly labeled category photographic preview on the storefront; original image records and gallery thumbnails remain authoritative, including staff uploads. A distinct verified cover/gallery/variant photo set for every item is outstanding.

## Verification

Baseline 123 existing tests passed in 6.76 s. Final isolated PostgreSQL regression: 125 passed in 6.29 s. Two new tests verify editorial assets and legacy-only preview behavior. An interim run collided with the temporary live-server test database; final suite used a unique POSTGRES_DB name. No owner database mutation, migration or media deletion was performed.

Browser: isolated PostgreSQL with 100 temporary demo products and temporary media. Desktop 1440: computed ivory background, four columns, 1440 scroll width; hero and seven category images loaded. Mobile 375: two columns, scroll width 375, fixed bottom navigation. Listing 20 products; sorting changed URL and first result; variable detail showed two valid options, selected price/stock updated, quantity incremented to 2, and zoom dialog opened. Browser screenshots were captured but some viewport transitions caused clipped captures; full visual acceptance and a complete screenshot set are still pending. These initial interactions preceded the final legacy-preview change. No accessibility certification, Lighthouse score, real user metrics or authenticated account visual acceptance claimed.

System check, migration consistency/plan, Ruff lint and format, uv lock, Tailwind/font build, JS syntax, Git whitespace, Compose configuration, demo dry run passed. npm warned about the existing http-proxy environment configuration. Default uv cache outside workspace denied writes; a scoped /tmp cache was used.

## Owner acceptance

Run npm ci, npm run build, uv run --locked pytest -v, uv run --locked python manage.py check, uv run --locked python manage.py makemigrations --check --dry-run, uv run --locked python manage.py migrate --plan, uv run --locked ruff check ., uv run --locked ruff format --check ., uv lock --check, node --check static/storefront/store.js, git diff --check, docker compose config --quiet, uv run --locked python manage.py load_demo_catalog --dry-run. Do not reload demo catalog in write mode.

Verify desktop/mobile homepage, category photography, product listing, search/filter disclosure and URL history, detail images and variant/quantity synchronization, zoom, mobile menu, login/account forms, keyboard focus and reduced motion. Review complete responsive widths and realistic distinct product asset requirements before accepting. No Phase 5 work is authorized.

Final browser pass after legacy preview integration: 16 homepage and 20 listing labeled preview cards, hero natural width 1440, Vazirmatn font loaded; desktop and mobile listing and detail screenshots, mobile menu opened and Escape restored focus, collapsed mobile filter opened, login form rendered, six live ring search suggestions. Listing measured no horizontal overflow at 320, 375, 390, 768, 1024, 1280, 1440 and 1920 CSS px (two, three and four columns as appropriate). Viewport transitions were sometimes asynchronously applied; 768 and 1280 were rechecked after reload. Browser screenshot transport did not provide standalone saved screenshot paths. Authenticated account screenshot, final full-page capture, exhaustive keyboard and reduced-motion validation remain outstanding. Fixed native filter disclosure state on viewport transitions after observing a hidden filter when expanding to desktop.

Fresh recovery and final catalog fingerprints matched exactly, including all 13 tables/relationship sets and zero missing referenced media. Inventory: 102 products, 8 categories, 3 attributes, 9 values, 137 images, 133 variants, 72 variant values, 36 variation dimensions, 106 specifications, 77 discounts, 2 additional categories, 1 retired SKU, 1 discount target. Prior Phase 4 final fingerprint also matched the recovery baseline. Historical Phase 3 discrepancy remains unexplained.

## Phase 4 final closure preparation

Closure addendum: owner Phase 4.1 acceptance 44/45 (one failed, none unverified); gallery arrows and missing mobile destinations corrected in Phase 4.2, whose owner acceptance is 25/25. No historical checks retroactively changed. See [final verification](phase-4.2-verification.md).
