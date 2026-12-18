# AWIM Phase 3

Baseline d6fd749 on feature/v2-motion-marketplace. The four local Phase 2.2 audits are excluded from the phase. Search can be extended in PostgreSQL without a migration or external service. Catalog verification is read-only on the original database. Automated database tests use isolated PostgreSQL.

## Stage 0 feature audit

| Feature | Existing implementation | Gap and verification |
| --- | --- | --- |
| Navigation | Header details menu and eight department routes | Improve desktop grouping, focus and mobile navigation. Check keyboard, touch and all eight links. |
| Search | Public title matching and live suggestions | Normalize and rank title, SKU, model and specifications. Test exact and partial matches and publication gates. |
| Department filters | Listing variants, specification values, sorting and pagination | Scope available facets by department and preserve shareable URLs. Test combined filters and empty results. |
| Cards | Shared card, price, reviews and wishlist | Improve metadata and affordances. Verify development-preview and unavailable states. |
| Quick view | Existing public detail and selection endpoints | Add a bounded public summary with an ordinary detail link. Test visibility and keyboard dismissal. |
| Comparison | Product specifications and prepared listing data | Add bounded, compatible comparisons. Test duplicate and oversized selections. |
| Product detail | SSR detail, image gallery and specifications | Improve information hierarchy while preserving review and pricing rules. Check mobile layout and fallback. |
| Sticky purchase panel | Existing variant and purchase forms | Present the same server-authoritative state in a responsive sticky panel. Verify disabled and available states. |
| Mini cart | Cart page, guest and authenticated services | Add private bounded summary with normal cart navigation. Test session isolation. |
| Recently viewed | Stable public detail slugs | Store bounded local history and filter against publication state. Check deduplication and clear behavior. |
| Related products | Public product query and category relationships | Improve relevance and deterministic fallback. Check exclusion and bounded query counts. |
| Wishlist and saved items | Wishlist app, cart saved items and shopping actions | Improve presentation and synchronization through existing services. Test ownership and CSRF. |

Reuse existing catalog, account, cart, checkout and review services. Additive migrations require isolated testing and separate authorization before applying to the original database. Public views must use existing visibility rules. Private shopping responses must retain session isolation and avoid shared caching.

## Stage A — Navigation and search

The existing details menu now displays all eight department links in a responsive grid. It retains keyboard activation, Escape, outside dismissal and ordinary links. Search applies Persian letter and digit normalization, treats common separators and zero-width non-joiners as spaces, and matches up to twelve tokens within 120 characters. Tokens may match titles, summaries, descriptions, structured values or active SKUs. Exact titles and SKUs rank first, followed by exact specification values, title prefixes and partial title matches. PostgreSQL expressions and correlated existence checks avoid duplicate rows. This was the Phase 3 baseline; Phase 3.1 subsequently added controlled one-edit matching as described below.

The suggestion endpoint returns at most six public products and includes department, thumbnail and purchase availability. It presents a confirmed selling price only for a purchasable result. The browser debounces input, aborts stale requests, handles error and empty states, and supports arrow keys and Escape. Recent submitted queries are browser-local, limited to six, with individual and global removal and a 30-day display window. There are no external search calls.

## Stages B and C — Discovery and product pages

Listing facets only expose specification and active variant values present in the search or department result set. Filter links retain query parameters, and active filters can be removed individually. Cards show source-backed brand information where recorded and retain explicit development, pending-price and unavailable states.

Quick view uses an accessible native dialog and server-rendered summary, with an ordinary page fallback. Simple purchasable products use the existing protected add endpoint. Phase 3.1 subsequently added direct variable selection, retaining the full product form link. Comparison supports four products in the same category with a shared structured specification other than model or brand. It uses a shareable URL and bounded session storage, shows price and availability states, and leaves missing cells explicit.

The product page retains the existing variant and gallery engines. The desktop purchase panel is sticky; Phase 3.1 replaced the mobile shortcut with a synchronized purchase bar. Related products prioritize shared specification values within the same category. Recently viewed uses up to eight browser-local slugs, resolved through current public visibility. Product sharing uses the browser share sheet or a canonical URL copy.

## Stage D — Shopping workflows

The private cart summary uses current session quantities and authoritative catalog price and availability calculations. It displays the first five lines and totals all valid lines. Phase 3.1 added in-place quantity and removal responses using the existing cart actions. The checkout link appears only when all lines are valid. Cart and wishlist counters continue to use existing full-page and HTMX update paths. Wishlist controls now appear in quick view and development detail pages. The wishlist and saved-item sections link to each other. Existing saved-item actions preserve the selected variant and quantity and revalidate availability when restoring.

## Stage E — Verification and acceptance

No dependency or schema changes. Configuration, payment, checkout and historical business rules remain in the existing services. No original-database mutations were made. Read-only verification found 8 categories, 0 subcategories, 40 public products, 5 archived products, 45 total and 0 purchasable. Jewelry 13 and Gifts product 305 were present. Existing Phase 2.2 commercial limitations continue to apply.

A single bounded search query for Sony WH-CH520 took 15.46 ms against the original local 40-product development catalog. This is a local sample, with no production-scale or browser performance result. Semantic links/forms, focus dismissal, dialog restoration, bounded storage, publication filtering, private cart caching and normal form paths were reviewed. The initial managed browser run was blocked; the owner later verified the Chrome suite and responsive design.

Managed Chrome reached Playwright startup and exited with SIGABRT after a kill EPERM, before application assertions. The new browser test collected successfully, for 65 collected browser cases. Run the full suite in the owner Mac terminal:

```sh
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short
```

### Owner acceptance

Use the normal development site at http://127.0.0.1:8000/. Check desktop menu, mobile menu, Persian queries, English/model queries, rapid suggestions and keyboard controls, department filters, card states, quick-view focus, comparison, detail layout, gallery, purchase panel, mini cart, recent items, related items, wishlist, saved-item navigation, mobile layout, and homepage motion. Check the original database counts and preservation of historical data. Run purchase, stock, cart merge and checkout cases using isolated fixtures from the automated suite. Commercial selling remains disabled on the development assortment.

Phase 3 has no Torob integration, marketplace seller models, external search service, or public indexing changes. Stable server-rendered URLs and existing product identities remain available for those future integrations.

The final isolated non-browser run passed **402 tests in 41.10 seconds**, including the new search, visibility, comparison, and cart privacy coverage. The three existing JavaScript tests passed. Ruff lint and format, Django checks, migration consistency, JS syntax, uv lock consistency, production assets and Git whitespace checks passed. A read-only Django client smoke check against the original catalog returned HTTP 200 for home, listing, English search, detail, quick view and comparison. It used signed-cookie sessions for the smoke check only so CSRF token creation did not write database sessions.

These intermediate results preceded Phase 3.1 and the owner's successful Chrome run. The existing gallery, cart synchronization and saved-item domain logic are retained.

## Phase 3.1 — Completed corrections

Search normalizes Persian/Arabic letters and digits, common punctuation, spacing and zero-width non-joiners, and retains exact title, SKU and model priority. The bounded PostgreSQL regular expression fallback allows one omission, addition or adjacent transposition per query, limited to complete alphabetic title words of 4–24 characters. Other metadata and numeric model tokens use normalized exact or partial matching. Regex alternatives are escaped and bound as values. No extension, dependency, index or schema change was introduced.

Quick view uses the existing prepared public products, variant options, pricing, availability and cart actions. It displays selected model, price, stock and quantity, handles invalid or unavailable variants, and offers the full detail page and ordinary form submission. Aborted stale responses cannot replace a newer selection.

The mobile bar mirrors the existing purchase form, including selected variant, price, quantity and availability. Single-submission protection and history restoration apply to that form. Safe-area spacing leaves room for the bottom navigation. Development previews show their price state without a purchase action.

The mini-cart reads the same session-scoped cart data and returns server-rendered summary fragments after update/remove. Mutations are serialized while pending, with server-authoritative totals and counter updates. The dialog remains open after successful mutations. Business errors return HTTP 422 with current cart state. Uncertain transport failures retain the previous display, disable mutation controls and require reopening the cart to refresh its state. No uncertain write is automatically retried. Ordinary form paths return to the full cart.

## Phase 3.2 — Performance investigation and final acceptance

### Reproduced local benchmark

An isolated PostgreSQL database contained 240 deterministic purchasable fixture products, one structured specification per product, one covered variant per product and one session cart line. Each path was warmed up once then measured five times using Django's test client. SQL times measure cumulative cursor execution wall time, including database communication; request times also include ORM hydration, middleware and template rendering.

| Path | Queries | Median request ms | Median cumulative SQL ms |
| --- | ---: | ---: | ---: |
| Exact search | 8 | 219.21 | 168.98 |
| Partial search | 8 | 46.58 | 20.75 |
| Fuzzy search | 8 | 52.04 | 19.41 |
| Combined filters | 9 | 38.18 | 14.18 |
| Detail including related | 18 | 34.42 | 14.44 |
| Quick view | 8 | 10.74 | 4.20 |
| Mini-cart | 6 | 6.89 | 4.04 |
| Standalone related selection and card data | 6 | 12.14 | 6.89 |

The previous exact-search slowdown reproduced in two runs. PostgreSQL JIT was enabled at cost threshold 100,000. The full exact listing's query plan estimated cost 109,564.03 and executed in 151.52 ms, including 149.572 ms JIT compilation of 787 expressions. Full partial and fuzzy listing plans had costs 70,809.93 and 96,190.54, with no JIT. The bare exact selector executed in 1.424 ms. Thus complex compiled expressions, including the repeated normalization/ranking and typo eligibility expressions in the full listing, caused JIT compilation; result count did not explain the slowdown. With JIT disabled only inside the isolated benchmark transaction, exact requests fell to 57.90 ms and SQL time to 19.37 ms. Partial and fuzzy requests stayed approximately 44 and 52 ms. A second run yielded exact 210.21 ms with JIT and 53.17 ms without.

No production search or database configuration change was made. A per-request or global JIT setting would need additional workload evidence and introduces configuration/transaction tradeoffs inappropriate for the accepted closure. The benchmark inspected actual listing SQL with EXPLAIN ANALYZE. Related selection independently measured six queries including card prefetch and ratings. These are local results with a small deterministic dataset; production scale and end-to-end browser latency remain unmeasured.

### Requirement-to-test coverage

All twelve features are implemented and owner accepted. The owner-local browser suite passed 66 cases in 106.76 seconds. Those results are retained because Phase 3.2 changes only non-browser tests and documentation.

| Feature | Representative automated evidence |
| --- | --- |
| Navigation | test_awim_homepage_scene_controls_and_responsive_layout; test_awim_rapid_selection_and_history |
| Search | test_phase_three_catalog_discovery; test_phase_three_typo_tolerance_and_priority; test_phase_three_discovery_keyboard_and_cart_summary |
| Department filters | test_combined_variant_filters_and_quantity; listing pagination and query-budget regression |
| Cards | Existing visibility, discount, variant image and disabled-sale tests |
| Quick view | test_phase_three_quick_variant_and_mini_cart_mutation; test_phase_three_mobile_sticky_and_mini_cart |
| Comparison | test_phase_three_catalog_discovery (limits, public visibility and compatibility) |
| Detail | test_gallery_controls_and_ownership; test_variant_selection_latest_response; test_no_js_variable_selection |
| Sticky purchase | test_phase_three_mobile_sticky_and_mini_cart; storefront-purchase.test.cjs (duplicate submit and history restoration) |
| Mini-cart | test_phase_three_quick_variant_and_mini_cart_mutation; test_mini_cart_authenticated_owner_and_csrf; test_phase_three_mobile_sticky_and_mini_cart (totals, counter, removal and uncertain network recovery) |
| Recently viewed | test_phase_three_catalog_discovery (public resolution); bounded browser storage source review |
| Related products | test_related_products_visibility_relevance_and_bounded_queries |
| Wishlist/saved items | test_persistent_saved_and_wishlist; test_failed_restore_and_protected_catalog; test_merge_idempotent |

The new related-product regression excludes the current, archived, draft and out-of-department products, prioritizes a product sharing two structured values once, orders equal-time fallbacks by ID, limits to four, and asserts at most 21 total SQL queries including first-session overhead. Adding twelve eligible candidates retains the same result and query bound. Existing rapid selection, pending quantity guards, failure recovery and keyboard tests remain in the verified browser suite. The added Node test invokes the actual storefront submission listeners with lightweight DOM stubs. It checks repeat submission prevention and re-enabling after history restoration without adding a test framework. Dedicated browser assertions for rapid successive quick-view responses and very rapid mini-cart clicks are not isolated in the current suite; the request abortion and mutation serialization code was reviewed, and the owner accepted the functionality.

### Final owner verification and read-only preservation

The owner reported 405 non-browser tests passing in 46.70 seconds, 66 Chrome cases passing in 106.76 seconds, and all fifteen acceptance checks passed with no feedback: navigation, search, filters, cards, quick view, comparison, detail, sticky purchase, mini-cart, recently viewed, related products, wishlist and saved items, responsive design, homepage and department motion, and catalog preservation.

The original green_jewelry database was checked read-only on the verified cluster. Eight departments, zero subcategories, forty public products with five per department, five archived legacy products, forty-five parents, zero purchasable products, Jewelry #13 and Gifts #305 were confirmed. There are 17 orders, 18 order items with non-null snapshots, 18 reservations, 16 payment attempts, three reviews and nine moderation-history records. Two order items and two reservations retain detached historical variant IDs. No original data or migrations were changed.

Existing publication gates, CSRF, guest/auth isolation, server pricing and stock verification and SEO restrictions remain in effect. Accessible dialogs, keyboard behavior and responsive controls were accepted by the owner; no independent exhaustive accessibility audit is claimed. Commercial photograph clearance, independently verified demand, unverified prices, inventory sourcing and separate selling authorization remain outstanding. Future marketplace and Torob integration can use stable product identities and existing server-rendered routes. Phase 3 retains the original dependency and migration state.

Final Phase 3.2 isolated PostgreSQL suite passed 406 tests in 38.99 seconds. The command `node --test tests/*.test.cjs` passed four tests, with zero failed or skipped. Ruff lint and formatting, Django checks, migration consistency, JS syntax, production asset generation (Tailwind 4.3.5), dependency lock verification and Git whitespace checks passed. The owner-local 66 browser results remain valid for the unchanged browser-facing code and browser tests.

**PHASE 3 — ACCEPTED AND READY FOR COMMIT.** The proposed message is `Implement AWIM advanced shopping experience and product discovery`. The final scoped commit path list is /tmp/awim-phase-3-commit-paths.txt. Four historical local audit outputs are excluded. The index remains empty. No commit, push or release operation was performed.
