# 14. Phase 6.2.3 — Product duplication and private preview

## 14.1 Product duplication

Implement individual product duplication using a dedicated transactional service.

Support:

- Simple products.
- Variable products.
- Draft products.
- Published products.
- Authorized archived source products.
- Incomplete products where valid draft creation is possible.

Copy appropriate catalog content:

- Persian and English titles.
- Descriptions.
- Category assignments.
- Specifications.
- Attributes.
- Variant configuration.
- Regular prices.
- Product images.
- Image ordering.
- Cover image selection.
- Development preview classification.

Generate:

- New product identity.
- New product SKU.
- New unique slug.
- New variant identities.
- New variant SKUs.

Every duplicate must:

- Remain draft.
- Have selling disabled.
- Have zero physical inventory.
- Have no inherited reservations.
- Have no inherited orders or payments.
- Have no inherited reviews.
- Have no inherited customer activity.
- Have no inherited active campaign or discount assignments.

Preserve the original product unchanged.

Use authoritative SKU allocation and retirement services.

Support safe repeated and concurrent duplication.

## 14.2 Media duplication safety

Inspect existing media ownership and deletion behavior.

Prefer independent storage copies when shared ownership is not safely supported.

Ensure:

- Original and duplicate images can be managed independently.
- Deleting duplicate images cannot damage the source.
- Filename collisions are prevented.
- Failed storage operations are handled.
- Database rollback does not leave unmanaged partial media.
- Existing image validation remains enforced.

Do not introduce a new media storage architecture.

## 14.3 Duplication administration

Add individual product control:

**ایجاد نسخه مشابه**

Require:

- Authenticated authorized staff.
- Source product access.
- Product creation permission.
- Applicable object-level restrictions.
- Confirmation.
- POST.
- CSRF protection.

Clearly explain that only saved information is copied.

Prevent unintended repeated submissions.

Redirect successful duplication to the new draft editing page.

Display readiness information and appropriate Admin creation history.

Do not implement bulk duplication.

## 14.4 Private product preview

Add individual product control:

**پیش‌نمایش محصول**

Reuse the actual storefront product detail presentation.

Support saved draft, published and authorized archived products.

Include:

- Gallery.
- Product titles.
- Descriptions.
- Specifications.
- Variant presentation.
- Appropriate price presentation.
- Persian RTL.
- English LTR.
- Responsive layouts.

Display a clear private-preview banner.

Require authenticated active staff and applicable product view authorization.

Enforce authorization on every preview request.

Apply private/no-store caching and noindex safeguards.

Do not create anonymous or publicly shareable preview links.

Do not expose unpublished products through public search, listings, recommendations, feeds, sitemap or quick view.

Disable preview commercial interactions.

Do not generate customer analytics, wishlist, comparison, review or recently viewed mutations.

Document existing direct-media accessibility limitations.

Do not claim public media files become private solely because preview HTML is protected.

## 14.5 Verification

Test duplication permissions, unique identifiers, concurrency, rollback, media cleanup, commercial-state reset, preview authorization, public visibility, cache controls, customer-activity isolation and desktop/mobile workflows.

# 15. Phase 6.2.4 — Configurable departments and navigation

Remove unnecessary hardcoded limitations preventing future department expansion.

Inspect the existing eight-department presentation architecture before implementation.

Preserve the current eight departments, URLs, artwork, ordering and storefront presentation.

Existing departments:

1. Jewelry.
2. Home and living.
3. Electronics.
4. Fashion.
5. Beauty.
6. Sports.
7. Bags.
8. Gifts and lifestyle.

Introduce configurable department presentation using existing category relationships and stable identifiers.

Allow authorized administrators to manage:

- Department visibility.
- Homepage visibility.
- Navigation visibility.
- Display order.
- Persian title.
- English title.
- Persian promotional caption.
- English promotional caption.
- Department artwork.
- Supported presentation style.
- Associated root category.
- Active/inactive presentation state.

Support future departments without requiring Python source modifications.

Preserve:

- Existing department routes.
- Existing category relationships.
- Existing jewelry compatibility behavior.
- Existing advanced navigation.
- Search and filters.
- Existing motion and transitions.
- Existing product cards.
- Existing mobile layout.

Use supported presentation configurations rather than allowing arbitrary template execution.

Validate artwork and configuration inputs.

Handle missing artwork gracefully.

Provide safe behavior for empty, inactive and newly created departments.

Do not automatically publish a newly created department.

Use deterministic migration or initialization logic to preserve existing presentation configuration.

Test future department creation using isolated fixtures.

Do not add a ninth department to the actual development catalog.

# 16. Phase 6.2.5 — Bilingual catalog management

Improve professional Persian and English catalog administration.

Provide clear management of:

- Product titles.
- Product descriptions.
- Product specifications.
- Relevant category content.
- Department presentation content.
- Image alternative text.
- Appropriate SEO fields.

Implement bilingual completeness assessment.

Distinguish:

- Required Persian content.
- Missing English translations.
- Optional content.
- Publication blockers.
- Commercial readiness warnings.

Missing optional English content must not automatically become a new publication blocker.

Do not fabricate translations.

Do not automatically send product content to external translation services.

Provide:

- Clear Persian field labels.
- Appropriate RTL and LTR field direction.
- Organized bilingual editing.
- Translation completeness indicators.
- Practical filters or administrative queues for incomplete translations.
- Existing language fallback behavior where appropriate.

Preserve existing storefront language selection.

Do not change public URL routing during this stage.

# 17. Phase 6.2.6 — Professional media management

Improve product image management using the existing media architecture.

Support:

- Reliable image ordering.
- Cover image selection.
- Clear upload validation feedback.
- Persian alternative text.
- English alternative text.
- Responsive image delivery.
- Appropriate thumbnail and detail-image renditions.
- Responsive `srcset` where justified.
- Efficient lazy loading.
- Appropriate image dimensions.
- Existing gallery interactions.
- Existing quick-view behavior.

Preserve current image validation protections, including applicable:

- File-size limits.
- Pixel limits.
- Supported formats.
- Static image requirements.
- EXIF handling.
- Transparency handling.
- WebP optimization.

Do not weaken existing image safety controls.

Avoid unnecessary reprocessing of existing files.

Do not destructively replace original media.

Generate additional renditions safely where required.

Preserve all existing 507 media files.

Provide read-only media inventory and orphan-candidate reporting.

Do not automatically delete orphan candidates.

Distinguish confirmed references, generated renditions and uncertain ownership.

Handle storage failure and cleanup safely.

Test image ordering, cover selection, invalid uploads, rendition generation, deletion protection and responsive storefront rendering.

# 18. Phase 6.2.7 — Integrated catalog verification

Verify the complete Phase 6.2 catalog management experience.

Cover:

- Product creation.
- Product editing.
- Product readiness.
- Publication.
- Return to draft.
- Archive.
- Restoration.
- Protected deletion.
- Duplication.
- Private preview.
- Configurable departments.
- Bilingual content.
- Media management.
- Existing storefront search.
- Existing navigation.
- Existing filtering.
- Existing quick view.
- Existing comparison.
- Existing wishlist.
- Existing mini-cart.
- Existing responsive layouts.

Run:

- Full non-browser PostgreSQL regression.
- Complete browser regression.
- JavaScript regression.
- Django checks.
- Ruff checks.
- Migration verification.
- Translation verification.
- Asset build.
- Git whitespace verification.

Investigate unexpected browser console errors and failed resources.

Do not proceed with unresolved material regressions.

Create the Phase 6.2 checkpoint commit.

# PART C — PHASE 6.3 INVENTORY AND PRICING INTEGRITY

# 19. Inventory movement ledger

Implement an append-only inventory movement history.

Preserve the existing authoritative stock field and reservation architecture.

Do not replace existing inventory semantics unnecessarily.

Each applicable inventory movement should record:

- Product variant.
- Movement type.
- Previous physical stock.
- Quantity change.
- Resulting physical stock.
- Reason.
- Authorized actor where applicable.
- Related order where applicable.
- Operation source.
- Timestamp.
- Idempotency information where required.

Support appropriate movement categories for:

- Manual stock adjustment.
- Initial stock entry.
- Commercial stock deduction.
- Approved inventory correction.
- Other existing legitimate inventory operations.

Keep physical stock movements separate from reservation changes.

Do not treat a reservation as physical stock deduction.

Ensure inventory updates and movement history are atomic.

Integrate existing payment-driven stock deduction without duplicating deductions.

Preserve exactly-once payment and inventory guarantees.

Do not fabricate historical movements.

Establish a clearly identified opening baseline for pre-existing inventory where necessary.

# 20. Inventory administration

Provide professional stock management using enhanced Django Admin and targeted operational views.

Include:

- Physical stock.
- Reserved stock.
- Available stock.
- Low-stock indicators.
- Out-of-stock indicators.
- Configurable low-stock thresholds.
- Inventory movement history.
- Product and variant filters.
- Authorized stock adjustments.
- Required adjustment reasons.
- Clear validation feedback.

Prevent negative stock and invalid adjustments.

Preserve existing reservation integrity.

Do not allow manual adjustment workflows to bypass commercial safeguards.

# 21. Price history

Implement append-only price change history.

Record applicable:

- Product or variant identity.
- Previous price.
- New price.
- Authorized actor.
- Reason.
- Timestamp.
- Operation source.
- Bulk operation identifier where applicable.

Preserve integer Toman representation.

Maintain existing authoritative pricing and discount rules.

Do not modify historical order snapshots when current prices change.

Do not fabricate historical price changes.

Provide practical price history inspection through administration.

# 22. Pricing administration

Improve:

- Regular price management.
- Variant price management.
- Existing promotional price visibility.
- Discount validation.
- Price adjustment confirmation.
- Price history visibility.
- Bulk price change preparation.
- Appropriate permissions.

Do not introduce speculative dynamic pricing.

Do not infer product costs or profit margins where no reliable cost data exists.

# 23. Phase 6.3 verification

Test:

- Atomic stock movements.
- Concurrent adjustments.
- Reservations.
- Payment callbacks.
- Exactly-once deductions.
- Insufficient stock.
- Invalid adjustments.
- Price history.
- Price changes.
- Historical order preservation.
- Permissions.
- Audit integrity.
- Low-stock behavior.

Run relevant PostgreSQL concurrency and commercial regression tests.

Create the Phase 6.3 checkpoint commit.

# PART D — PHASE 6.4 BULK CATALOG MANAGEMENT AND DATA PORTABILITY

# 24. Mandatory CSV import and export

Implement professional CSV-based catalog data portability.

Native XLSX support is deferred.

Provide Excel-compatible CSV where practical.

Support UTF-8 Persian and English content.

Provide downloadable templates and documented column definitions.

Support appropriate:

- Product records.
- Variant records.
- Category references.
- Product descriptions.
- Specifications.
- Prices.
- Stock information.
- Existing media references where safely supported.

Use separate templates or related CSV structures where necessary.

Do not create an ambiguous format that cannot reliably represent variable products.

# 25. Import workflow

Implement:

1. File upload.
2. Format validation.
3. Dry-run analysis.
4. Row-level validation.
5. Duplicate detection.
6. Proposed change summary.
7. Explicit confirmation.
8. Transactional execution.
9. Result reporting.

Requirements:

- Clear row and field error messages.
- No mutation during dry run.
- Detect stale data between validation and execution.
- Prevent duplicate execution.
- Enforce file-size and row-count limits.
- Use appropriate permissions.
- Validate all identifiers.
- Preserve retired SKU protections.
- Validate category references.
- Validate variant relationships.
- Prevent unauthorized record updates.

New imported products must remain drafts with selling disabled.

Do not automatically publish imported products.

Do not automatically enable selling.

Use all-or-nothing transactional execution for confirmed import batches unless a different explicitly documented mode is justified.

Do not fetch arbitrary external image URLs.

Do not introduce unsafe server-side URL fetching.

# 26. Export workflow

Support authorized export of appropriate catalog data.

Provide:

- Persian-compatible encoding.
- Consistent column ordering.
- Stable identifiers.
- Product and variant relationships.
- Relevant filters.
- Safe spreadsheet formula handling.
- Documented export/import compatibility.

Do not export credentials, customer secrets or unnecessary personal information.

# 27. Bulk operational changes

Implement controlled bulk:

- Price updates.
- Stock adjustments.
- Appropriate catalog field updates.

Use:

- Dry-run previews.
- Explicit confirmation.
- Validation.
- Appropriate permissions.
- Stale-data detection.
- Audit history.
- Inventory movement ledger.
- Price change history.
- Accurate result reporting.

Do not bypass authoritative stock or pricing services.

# 28. Phase 6.4 verification

Test malformed files, invalid encoding, duplicate rows, missing references, stale imports, unauthorized operations, rollback, replay, formula injection, identifier integrity and successful import/export round trips.

Use isolated fixtures.

Do not import into the actual development catalog.

Create the Phase 6.4 checkpoint commit.

# PART E — PHASE 6.5 BUSINESS ADMINISTRATION AND OPERATIONS

# 29. Administration architecture

Use the approved hybrid approach:

- Enhanced Django Admin for advanced record management.
- Targeted operational dashboards for routine business workflows.
- Shared Django authentication.
- Shared permissions.
- Shared authoritative services.
- Server-rendered templates.
- Tailwind styling.
- HTMX only where useful.

Do not create a separate frontend application.

Maintain Persian-first, responsive and accessible administration.

# 30. Operational dashboard

Provide a practical business overview containing accurate available metrics.

Include appropriate:

- Orders requiring attention.
- Verified paid orders.
- Orders awaiting fulfillment.
- Shipping status.
- Payment reconciliation cases.
- Low-stock products.
- Out-of-stock products.
- Draft products.
- Catalog readiness warnings.
- Missing translation queues.
- Pending review moderation.

Provide links to relevant authorized workflows.

Avoid unnecessary database queries.

Do not fabricate business metrics.

Clearly distinguish development and simulated activity from verified commercial activity.

# 31. Order fulfillment

Inspect and improve existing fulfillment workflows.

Support appropriate:

- Paid-order review.
- Preparation status.
- Shipment status.
- Delivery status.
- Tracking information.
- Shipping provider information.
- Authorized fulfillment updates.
- Internal operational notes.
- Status history.
- Practical filtering.

Preserve existing authoritative order and payment states.

Do not mark an unpaid order as paid through fulfillment controls.

Do not permit unauthorized state transitions.

Do not invent carrier integrations.

# 32. Returns and refund administration

Provide controlled operational handling for:

- Return requests.
- Cancellation requests.
- Refund review.
- Internal notes.
- Approval or rejection where supported.
- Related order and payment references.
- Operational status history.

Do not implement automatic real refunds.

Do not contact live payment providers.

Do not mark a refund as externally completed without authoritative evidence.

If actual commercial return policies are undecided, use configurable draft policies and document the decision required before launch.

Do not invent legally binding policies.

# 33. Payment reconciliation administration

Provide a protected administrative interface for existing payment reconciliation capabilities.

Reuse the authoritative reconciliation service.

Include:

- Unresolved payment attempts.
- Timeout cases.
- Pending verification.
- Relevant order identity.
- Existing provider reference.
- Previous reconciliation history.
- Appropriate operator feedback.

Do not allow manual forced payment success.

Do not bypass merchant identity verification.

Any operation that could contact a provider must require explicit confirmation and remain simulated during Phase 6 verification.

Preserve exactly-once payment and stock behavior.

# 34. Customer support and review operations

Improve appropriate existing workflows for:

- Customer account lookup.
- Customer order history.
- Internal support notes.
- Review moderation.
- Product review approval and rejection.
- Relevant operational filtering.

Restrict access to customer personal information.

Do not build a full CRM.

Do not introduce unnecessary customer data collection.

# 35. Operational notifications

Improve relevant existing notification workflows.

Use existing messaging architecture.

Support appropriate:

- Order status notifications.
- Fulfillment notifications.
- Operational event visibility.
- Notification delivery records where supported.
- Retry or failure visibility.
- Idempotent notification generation.

Do not send real SMS messages.

Use simulated providers and isolated tests.

Do not duplicate notifications during retries.

# 36. Business reporting

Provide accurate operational reports for:

- Verified commercial order counts.
- Verified revenue.
- Order status distribution.
- Product sales quantities.
- Shipping charges.
- Relevant product and category performance.
- Inventory availability.
- Low-stock records.
- Payment reconciliation cases.

Requirements:

- Count verified commercial orders once.
- Exclude simulated transactions from actual revenue.
- Preserve historical order amounts.
- Separate shipping charges where appropriate.
- Use Asia/Tehran business date boundaries.
- Support appropriate Jalali date presentation.
- Support useful date filters.
- Document historical category attribution limitations.

Do not infer profit without reliable cost data.

Do not introduce a full accounting system.

Do not fabricate historical sales information.

# 37. Phase 6.5 verification

Test:

- Staff authorization.
- Dashboard metrics.
- Order transitions.
- Payment reconciliation.
- Refund review safeguards.
- Notification idempotency.
- Customer privacy.
- Reporting accuracy.
- Historical commercial integrity.
- Desktop and mobile usability.

Create the Phase 6.5 checkpoint commit.

# PART F — PHASE 6.6 STORE CONFIGURATION, POLICIES AND TECHNICAL SEO

# 38. Editable store configuration

Replace appropriate hardcoded business information with controlled editable configuration.

Support relevant:

- Store display name.
- Persian and English business descriptions.
- Business contact information.
- Customer support information.
- Business address where supplied.
- Social media links.
- Business hours.
- Store announcements.
- Appropriate storefront contact presentation.

Do not invent business information.

Keep deployment secrets and security-sensitive settings in environment configuration.

Do not store provider credentials in ordinary editable store settings.

# 39. Policy management

Implement editable bilingual policy content for appropriate:

- About us.
- Contact information.
- Shipping information.
- Returns and exchanges.
- Privacy information.
- Terms and conditions.
- Frequently asked questions.

Support:

- Draft policy content.
- Controlled publication.
- Revision history.
- Appropriate timestamps.
- Staff permissions.

Do not invent final legal policies.

Preserve existing public routes.

Use clearly identified placeholders or unpublished drafts where owner information is unavailable.

Final legal and commercial approval belongs to Phase 9.

# 40. Store operational controls

Provide controlled store operation settings where appropriate.

Include:

- Store announcements.
- Temporary purchase suspension.
- Clear storefront purchase availability messaging.

Purchase suspension must block new commercial purchase initiation.

Do not interrupt authoritative verification of already initiated payments.

Do not corrupt pending orders or reservations.

Do not disable essential existing payment callback handling.

Do not introduce maintenance controls that bypass deployment security.

# 41. Technical SEO

Inspect and improve existing:

- Page titles.
- Meta descriptions.
- Canonical URLs.
- Sitemap.
- Robots directives.
- Open Graph metadata.
- Product structured data.
- Breadcrumb structured data.
- Category metadata.
- Image alternative text.
- Slug history and redirects.
- Public product visibility.

Ensure:

- Draft products are not indexed.
- Archived products are not publicly indexed.
- Private previews are not indexed.
- Development preview classification is respected.
- Structured data does not claim unavailable products are purchasable.
- Product price and availability metadata remain accurate.
- Existing public URLs remain functional.

Implement safe slug-change redirects where justified.

Prevent redirect loops and unsafe external redirects.

# 42. English SEO routing decision

The owner previously deferred the final English SEO routing decision to Phase 6.6.

Audit:

- Existing language selection.
- Current URL architecture.
- Canonical behavior.
- Search indexing implications.
- Potential `/en/` route architecture.
- Redirect compatibility.
- Hreflang requirements.
- Existing Persian URL preservation.

Implement non-breaking technical SEO improvements.

If dedicated English URLs require a significant public routing migration, document the recommended architecture and defer the migration for explicit owner approval.

Do not silently replace existing public URLs.

Do not implement incorrect hreflang references to URLs that do not provide the corresponding language content.

# 43. Phase 6.6 verification

Test:

- Configuration permissions.
- Policy revisions.
- Policy publication.
- Existing route compatibility.
- Store suspension behavior.
- Pending payment verification preservation.
- SEO metadata.
- Sitemap exclusions.
- Redirect safety.
- Persian and English presentation.
- Responsive public layouts.

Create the Phase 6.6 checkpoint commit.

# PART G — PHASE 6.7 INTEGRATED VERIFICATION

# 44. End-to-end operational verification

Execute representative complete operational workflows using isolated PostgreSQL databases and simulated providers.

Required scenarios:

1. Create a new department.
2. Create a simple product.
3. Create a variable product.
4. Add bilingual catalog content.
5. Upload and manage product images.
6. Review product readiness.
7. Privately preview the product.
8. Duplicate the product.
9. Configure inventory.
10. Configure pricing.
11. Publish an eligible product.
12. Complete simulated customer authentication.
13. Complete simulated checkout.
14. Complete simulated payment verification.
15. Verify exactly-once stock deduction.
16. Verify inventory movement history.
17. Verify historical price and order integrity.
18. Fulfill an order.
19. Verify notification behavior.
20. Review business reports.
21. Export catalog data.
22. Import valid catalog data through dry run and confirmation.
23. Archive a product.
24. Restore it to selling-disabled draft.
25. Verify public visibility and SEO behavior.

Include negative, failure and concurrency scenarios.

Use simulated provider responses only.

# 45. Performance verification

Use isolated representative catalog datasets.

Target catalog sizes:

- 100 products.
- 1,000 products.
- 10,000 products.

Use realistic representative variant, image and category distributions where practical.

Do not populate the actual development database with benchmark records.

Measure relevant:

- Homepage rendering.
- Department pages.
- Search.
- Combined filters.
- Product details.
- Quick view.
- Product list administration.
- Product editing.
- Readiness assessment.
- Inventory reporting.
- Operational dashboard.
- CSV import validation.
- CSV export.
- Bulk price and stock operations.

Record:

- Dataset size.
- Environment.
- Query counts.
- Median latency.
- Relevant percentile measurements.
- Memory or resource observations where practical.
- Identified bottlenecks.

Compare with available historical benchmarks where methodology is comparable.

Correct confirmed N+1 queries and material bottlenecks.

Do not introduce infrastructure solely to satisfy hypothetical scaling requirements.

Do not claim production-scale guarantees from local benchmarks.

# 46. Security verification

Perform a targeted application security review.

Inspect and test:

- Authentication.
- Staff permissions.
- Object-level access.
- CSRF protection.
- POST mutation boundaries.
- Confirmation tampering.
- Stale requests.
- Duplicate submissions.
- Private preview isolation.
- Cache isolation.
- File upload validation.
- CSV injection.
- Unsafe URL handling.
- Sensitive data exposure.
- SQL injection protections.
- Cross-site scripting protections.
- Redirect safety.
- Payment verification.
- Inventory concurrency.
- Audit consistency.
- Secret handling.
- Existing production security configuration.

Correct confirmed defects within authorized scope.

Classify findings by severity.

Do not describe the review as an independent penetration test.

Do not perform intrusive testing against external services.

# 47. Complete final regression

After all implementation refinements, run:

- Full PostgreSQL non-browser regression.
- Complete authenticated browser regression.
- Complete JavaScript regression.
- Django system checks.
- Migration consistency.
- Migration application verification.
- Ruff linting.
- Ruff formatting verification.
- Dependency lock consistency.
- Tailwind and frontend asset build.
- Persian translation compilation.
- Translation consistency.
- Git whitespace verification.
- Relevant security regression.
- Relevant PostgreSQL concurrency regression.

Report exact commands and actual results.

Distinguish:

- Passed tests.
- Failed tests.
- Skipped tests.
- Deselected tests.
- Historical tests.
- Overlapping targeted executions.

Do not count historical or overlapping executions as unique final coverage.

Do not claim complete verification when mandatory tests could not run.

# 48. Browser and visual verification

Verify representative desktop and mobile workflows.

Inspect:

- Persian RTL.
- English LTR.
- Responsive layouts.
- Document-level horizontal overflow.
- Form usability.
- Validation feedback.
- Confirmation dialogs.
- Dashboard readability.
- Product media presentation.
- Existing storefront motion.
- Existing HTMX interactions.
- Browser console errors.
- Failed resource requests.
- Keyboard navigation.
- Visible focus.
- Accessible control labels.

Capture representative screenshots using isolated fixtures.

Do not suppress unexpected browser errors.

# 49. Final preservation verification

Compare actual development records with the initial verified baseline.

Preserve:

- Existing product identities.
- Existing variant identities.
- Existing SKU values.
- Existing category identities.
- Existing historical order records.
- Existing payment records.
- Existing stock quantities.
- Existing reservations.
- Existing product image relationships.
- Existing media files.
- Product #305 absence.
- Owner-established product lifecycle states.
- Zero selling-enabled development products.
- Four historical audit files.

Account separately for authorized:

- New schema.
- New permissions.
- New configuration records.
- Deterministic department configuration initialization.
- New generated media renditions.
- Other approved metadata changes.

Do not claim identical whole-database fingerprints when authorized migrations introduce expected records.

Compare appropriate existing business-record fingerprints and explain expected differences.

Create the Phase 6.7 verification checkpoint commit if all required technical checks pass.

# PART H — PHASE 6.8 FINAL TECHNICAL ACCEPTANCE

# 50. Documentation

Update appropriate existing documentation, including:

- `docs/development-roadmap.md`
- `docs/requirements.md`
- `docs/architecture.md`
- `docs/database-design.md`
- `docs/decisions.md`
- `docs/progress.md`
- `docs/deployment-runbook.md`
- `docs/awim/phase-6.md`
- `docs/awim/phase-6-execution.md`

Create:

`docs/awim/phase-6-operational-guide.md`

The operational guide must explain:

- Product creation.
- Product readiness.
- Product duplication.
- Private preview.
- Product lifecycle management.
- Department configuration.
- Bilingual content.
- Media management.
- Inventory adjustment.
- Inventory history.
- Pricing.
- Price history.
- CSV import.
- CSV export.
- Bulk changes.
- Order fulfillment.
- Payment reconciliation.
- Returns and refund review.
- Review moderation.
- Operational reporting.
- Store configuration.
- Policy management.
- SEO administration.
- Staff permissions.

Provide practical Persian interface terminology.

Preserve historical documentation.

Do not rewrite previous verification evidence.

# 51. Final acceptance matrix

Create a comprehensive acceptance matrix covering every authorized Phase 6 requirement.

Group criteria by:

- Phase 6.2.2 closure.
- Product duplication.
- Private preview.
- Department configuration.
- Bilingual catalog management.
- Media management.
- Inventory integrity.
- Pricing integrity.
- CSV import and export.
- Bulk operations.
- Business administration.
- Fulfillment.
- Payment reconciliation.
- Customer support.
- Reporting.
- Store configuration.
- Policy management.
- Technical SEO.
- Performance.
- Security.
- Regression verification.
- Data preservation.
- Documentation.

Use:

- PASS.
- FAIL.
- BLOCKED.
- NOT VERIFIED.
- DEFERRED WITH REASON.

Provide concrete supporting evidence.

Do not classify a requirement as PASS without verification.

# 52. Git checkpoint policy

The owner authorizes scoped local implementation checkpoint commits for the completed technical stages of Phase 6.

Required major checkpoints:

1. Phase 6.2.2 final closure.
2. Phase 6.2 integrated catalog management.
3. Phase 6.3 inventory and pricing.
4. Phase 6.4 bulk catalog management.
5. Phase 6.5 business operations.
6. Phase 6.6 store configuration and SEO.
7. Phase 6.7 integrated technical verification.

For every commit:

- Review the exact file manifest.
- Verify the staged diff.
- Verify whitespace.
- Exclude unrelated files.
- Exclude secrets.
- Exclude environment files.
- Exclude database dumps.
- Exclude test artifacts.
- Exclude historical untracked audit files.
- Record the full commit hash.

Do not use indiscriminate staging.

Do not push.

Do not merge.

Do not change branches.

Do not rewrite existing Git history.

Do not create a release tag before final owner acceptance.

Final Phase 6.8 acceptance documentation and any remaining final closure changes must be presented for owner review.

# 53. Consolidated owner acceptance

Do not request routine owner manual testing after every internal stage.

Instead, provide one consolidated manual acceptance guide at the end.

Organize it into practical workflows.

Keep the manual checklist focused on real operator usability rather than requiring the owner to repeat every automated test.

Provide representative isolated-fixture screenshots where available.

Explain how the owner can verify the functionality safely.

Do not mutate the actual development catalog on the owner's behalf.

# 54. Final consolidated implementation report

Deliver a complete structured report containing:

## A. Executive summary

- Overall Phase 6 completion status.
- Completed stages.
- Incomplete stages.
- Outstanding blockers.
- Deferred owner decisions.

## B. Repository and Git evidence

- Actual repository.
- Branch.
- Initial HEAD.
- Final HEAD.
- Checkpoint commits.
- Final working-tree status.
- Historical file preservation.

## C. Implementation inventory

For every stage:

- Implemented functionality.
- Architecture.
- Changed files.
- New models and fields.
- New migrations.
- New permissions.
- Important implementation decisions.

## D. Operator experience

Explain the complete professional catalog and business administration workflow.

Include actual representative screenshots where available.

## E. Verification evidence

- Exact commands.
- Final regression counts.
- Test durations.
- Failures.
- Skips.
- Browser evidence.
- Concurrency evidence.
- Performance benchmarks.
- Security findings.

## F. Data preservation

- Initial and final database identity.
- Initial and final catalog counts.
- Existing business-record preservation.
- Existing media preservation.
- Expected migration-related changes.
- Product #305 absence.
- Selling-enabled product count.

## G. Acceptance matrix

Report every requirement with supporting evidence.

## H. Remaining limitations

Identify:

- Confirmed defects.
- Residual risks.
- Deferred features.
- Production-specific limitations.
- Owner business decisions.
- External provider dependencies.

## I. Owner manual acceptance checklist

Provide one consolidated checklist covering all completed Phase 6 functionality.

## J. Phase 7 readiness

Describe what is ready for production deployment and what still requires owner action.

Do not begin Phase 7.

# 55. Final classification

Use exactly one appropriate classification:

**PHASE 6 — TECHNICALLY VERIFIED, FINAL OWNER ACCEPTANCE PENDING**

or

**PHASE 6 — IMPLEMENTED, OWNER-LOCAL VERIFICATION REQUIRED**

or

**PHASE 6 — PARTIALLY COMPLETE, CORRECTIVE ACTION REQUIRED**

or

**PHASE 6 — IMPLEMENTATION BLOCKED, OWNER ACTION REQUIRED**

If execution limits interrupt the implementation, report:

**PHASE 6 — CHECKPOINT SAVED, CONTINUATION REQUIRED**

Include:

- Last completed stage.
- Last successful commit.
- Current working-tree state.
- Pending work.
- Exact continuation instructions.

Do not claim Phase 6 is complete merely because source code was written.

Technical completion requires implementation, verification, preservation evidence and documentation.

# 56. Final instruction

Begin by verifying the actual AWIM repository and completing Phase 6.2.2 Git closure.

Then proceed continuously through all remaining authorized Phase 6 stages.

Use the approved architecture.

Preserve existing functionality.

Correct defects as they arise.

Maintain persistent execution records.

Minimize unnecessary communication and repeated work.

Stop only at a genuine blocker, an unauthorized material decision, an execution limit or the final Phase 6 technical acceptance checkpoint.

Do not begin Phase 7.