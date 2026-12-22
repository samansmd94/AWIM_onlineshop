# AWIM Phase 6 — technical catalog and store management

Phase 5 closed at 1af1f1399ec3d967770e14a35e68650af145f632 with simulated providers. Phase 6.1 audit accepted. The [roadmap](../development-roadmap.md) preserves live gates and the earlier Green Jewelry history. 6.2.2 is authorized after the separate readiness commit.

| Phase | Scope |
|---|---|
| 6.1 | Operational audit |
| 6.2 | Professional catalog, categories and media |
| 6.3 | Inventory and pricing integrity |
| 6.4 | Bulk operations and mandatory CSV import and export. Native Excel deferred |
| 6.5 | Limited hybrid administration, fulfillment and reports |
| 6.6 | Store configuration, policies and technical SEO including the English routing decision |
| 6.7 | Integrated operational, security and performance verification |
| 6.8 | Owner acceptance and closure |

## Catalog sequence

1. 6.2.1 Product readiness and professional Admin usability (accepted).
2. 6.2.2 Controlled archive restoration into selling-disabled drafts.
3. 6.2.3 Product duplication and private draft preview.
4. 6.2.4 Configurable departments preserving all eight existing destinations.
5. 6.2.5 Bilingual completeness management.
6. 6.2.6 Media management improvements.
7. 6.2.7 Integrated catalog verification and acceptance.

The grouping of duplication, preview, media and verification is a planning interpretation pending detailed stage briefs. Later work requires separate authorization.

## 6.2.1 implementation

Product Admin reads a fresh persisted instance even on invalid submissions. Publication diagnostics call validate_publication and respect the archived transition lock. The switch uses Product.clean on an in-memory proposed value. Permission to enable a switch does not imply availability for checkout. Inventory figures require variant view or change permission in the new panel. The existing reservation annotation supplies stock totals. Optional English text and zero stock do not block publication. Existing validators can report issues in stages. Save and continue editing to refresh after corrections.

The product list adds a selling flag filter and identifies previews without per-row validation. No schema, checkout, SKU allocation or public route changes.

## Evidence

Read-only RequestFactory queries before and after on the same development catalog were 10/10 for the list, 9/9 for add and 18/28 for preview 265. The extra reads include independent saved data, publication checks, model validation, specifications and reservation-aware inventory. Assessment query count stayed constant across one to four variants with multiple images. These are local observations, not production capacity estimates.

The initial PostgreSQL suite passed 521 tests in 51.39 seconds. A separate authenticated Chrome creation/edit test passed at desktop and mobile widths. Five JavaScript tests passed. Development cluster 7714222304223326245 retained matching aggregate fingerprints across 39 business tables and 507 media files. Product 305 stayed archived and all selling flags stayed off.

Manual review should use isolated fixtures. Check draft guidance, missing cover feedback, a zero-stock publishable item, a variable item, a development preview and a view-only account. Verify saved-state feedback after invalid input, keyboard operation and narrow screens. Owner acceptance subsequently received.

Final targeted PostgreSQL and Chrome rerun after guidance and permission coverage changes passed 109 tests with 79 deselected in 20.33 seconds. This overlaps the initial suite.

## 6.2.1 closure

Owner accepted 26/26 technical and 10/10 manual usability criteria. The six-transition investigation (one isolated integration test and four regression cases) confirmed that the archive lock predates readiness. No readiness correction needed. The owner approved dedicated restoration authorization, individual controls and bulk improvements for 6.2.2 covering L-01 silent skips, L-02 false change messages, L-03 incomplete mixed results and L-04 missing lifecycle history.

After the previous 45-product checkpoint the owner archived #303 and intentionally deleted #305. Keep #305 absent and preserve retired codes. New accepted baseline is eight active roots, 44 parents (38 published, six archived), zero selling enabled, 27 variants, 45 image rows and 507 files. Preview #303 remains archived with selling off. Closure checks passed including six targeted PostgreSQL tests, Django, migrations, Ruff, translations and matching investigation fingerprints.
