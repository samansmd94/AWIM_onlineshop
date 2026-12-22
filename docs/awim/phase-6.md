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

## 6.2.2 — controlled restoration and lifecycle management

Readiness closed in 906305f1fefa585b983ce8638880a019b237d268. The expanded scope below is implemented for owner review. No 6.2.3 work is authorized.

### Staff and permissions

Apply catalog.0009_product_restore_permission via Django migrate. This alters model options only. Post-migration permission creation adds catalog.restore_archived_product. No accounts or groups are granted access automatically. A superuser can open the staff account in Accounts, then Permissions, or edit the appropriate staff group. Assign both catalog.change_product and «اجازهٔ بازیابی محصولات بایگانی‌شده به پیش‌نویس». Verify active staff status and test access with the intended account. The Persian label is applied to the two assignment forms without changing stored permission identifiers. Ordinary product editing on archived objects remains denied.

### Operator workflow

Open a product and locate «مدیریت وضعیت محصول» above saved readiness. For active records either edit the existing publication field and save normally or use the separate saved-data controls. Before using shortcuts, save and continue editing to keep edits. The checkbox explicitly accepts discarding unsaved edits, including when moving to an archive confirmation. Publish uses the ordinary validator. Return to draft leaves the current selling flag alone. Archive requires confirmation and disables selling.

On an archived record choose «بازیابی به پیش‌نویس», check the identity and choose «تأیید بازیابی» or «انصراف». The restored product is hidden, draft and selling-disabled. Review readiness, correct missing details, save and publish separately. Publishing does not switch on sales. Development previews still cannot sell. The owner's #303 is reserved for owner testing. Never reconstruct #305.

For multiple products select rows on the list, choose the appropriate lifecycle action and run it. Archive and restore require a second confirmation. The signed selection governs even if filters or browser fields change. Only archived rows qualify for restoration. Deleted or changed records count as conflicts. Counts distinguish changed, unchanged, ineligible, denied, invalid and conflicting rows. Details are bounded to four examples. Reload and reselect if the confirmation expires. Check each product's History for successful transitions including operator, time, source and old/new state. Ordinary edits extend Django's existing event.

### Consistency and verification

Admin routes require staff login, CSRF and POST. Timestamped signatures bind the staff user, action, selected IDs, versions, source and confirmation stage for 15 minutes. After locking the product, check access and saved version again. The dedicated service validates structural links, preview stock and retired or colliding identifiers without requiring complete publication content. It updates only lifecycle state, selling flag and modification time. No order, payment, inventory or media write occurs. The existing set_status archive guard remains. Each item and history entry commit together. Expected failures are isolated per item. Unexpected database errors roll back the current item, not earlier independent commits. A separate authorized deletion can still win after restoration. Expired, repeated and missing requests cannot recreate records.

Read-only RequestFactory SQL counts before/after were list 10/10, edit #265 28/28, archived #303 15/15, standalone assessments 10/10 and 3/3 respectively. Isolated mixed publication of four rows including redirect used 53 queries and a two-row restoration POST used 31. Bulk work scales per product and should use manageable selections. These are local observations. No earlier equivalent bulk timing is claimed.

Isolated PostgreSQL tests cover competing restore, delete and draft requests, history rollback, permissions, stale versions, mixed results, multi-variant data and pending and paid purchase snapshots. Chrome exercises restoration, cancellation, unsaved changes, separate publication, draft, archive, mixed bulk actions and restricted access at 390 and 1366 pixels. Full browser regression remains required in 6.2.7.

Final locked verification passed 538 non-browser PostgreSQL tests (53.50 s), 5 selected Chrome tests (79 deselected, 13.69 s), and 5 JavaScript tests. Django checks, migration consistency, Ruff (199 formatted files), gettext and Git whitespace passed. Catalog 0009 applied, no direct staff or group grants. The 39-table business digest remained 7f8a51a39189cd95b3fabaf4e8ac64c0d2dd1d201643e08f94b5af88335c2733 and 507-file digest remained 99f5b5832cbcb0a4d7bbbee498b420e90bb3b293fe1aa536c2157f6bdf9f477e. These exclude Django administrative metadata. The revised 44-product baseline is intact. Owner acceptance pending.

### Owner verification and final bulk refinement (pending acceptance)

The owner accepted the original 43 technical criteria and completed 14/14 manual checks, including restoring and republishing #303. The preceding archived checkpoint and test counts are historical. The fresh read-only baseline has eight active root categories, 44 parents (39 published previews, five archived, zero drafts), zero selling-enabled products, 27 variants, 45 image rows and 507 media files. #303 (AWIM-REAL-PRANCE-MUG921K) is published, selling-disabled and retains its image. #305 remains intentionally absent.

The owner authorized one bulk draft action. The full list menu now contains «انتشار محصولات», «بازگشت به پیش‌نویس», «بایگانی محصولات» and «حذف محصولات انتخاب‌شده» subject to existing permissions. On individual archived records continue to use «بازیابی به پیش‌نویس».

Choose «بازگشت به پیش‌نویس» for published, archived or mixed selections. Published products use set_status and retain the selling flag. Drafts keep their timestamp. Archived products require product change plus catalog.restore_archived_product and use restore_archived_product with selling disabled. Without restoration authority, archived rows are counted as denied and ordinary eligible changes still proceed. If any authorized archive is selected, review the whole selection before choosing «تأیید عملیات». Cancel to leave every product untouched. Structural validation can still reject individual products at execution.

The user-bound 15-minute signature includes original status and version. A mismatch under lock is a conflict, never a new operation. Denied rows carry no identifier. The summary separates ordinary returns, restorations, existing drafts, denied, ineligible, invalid and conflicting records. Only successful writes produce history with the corresponding source and transition, atomic per product. Partial success remains possible. Details remain limited to four examples. The full browser suite remains a 6.2.7 gate. No closure or commit authorization for this refinement.

Refinement verification passed 541 non-browser PostgreSQL tests (50.57 s), five authenticated Chrome tests (79 deselected, 14.49 s) and five JavaScript tests. The overlapping targeted 61-test catalog run took 10.74 s. Ruff, Django, migrations, gettext and whitespace checks passed. The list remained at 10 queries, both sampled published edit pages at 28, mixed four-row publish at 53 including redirect and two-row restoration POST at 31. Before and after, 39 business tables matched d5400f80a891e77396184aa0a94d65a67dc730a385d848a410b0f76a9a55e99b. The 507-file digest matched the preceding checkpoint.

### 6.2.2 accepted

Owner confirmed 43 technical and 14 manual criteria plus 29 refinement and 10 final manual criteria (96/96). The preceding 551 regression executions are historical. Master authorization supersedes the earlier pending closure. See phase-6-execution.md for continuing checkpoints.

## Phase 6.8 technical review addendum

The owner accepted the historical lifecycle closure including 10/10 final refinement manual checks. The master authorization superseded earlier planning stop points. Prior evidence above remains historical. All seven implementation and verification checkpoints are local. No release tag, push or deployment. The [execution log](phase-6-execution.md) records verification, completed scopes and decisions. See the [acceptance matrix](phase-6-acceptance.md), [operator guide and manual checklist](phase-6-operational-guide.md), [benchmark](phase-6-performance.md) and [security review](phase-6-security.md).

The owner accepted all 42 manual checks with no requested corrections. Phase 6 technical implementation and owner review are complete. Do not begin Phase 7 without separate authorization.
