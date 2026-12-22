# AWIM operations guide

## Safe acceptance workspace

Use an isolated PostgreSQL test environment with temporary media and simulated providers. Confirm the database is a test database before editing. Never use the owner's development catalog for exercises. Leave #303 alone and #305 absent. A development preview remains non-commercial even after duplication. Screenshots use synthetic staff and empty queues. White gallery squares are placeholder test images.

## Prepare the catalog

1. Sign in with the staff password. Under تنظیمات نمایش بخش‌ها choose a stable lowercase key, a compatible active root, bilingual titles and captions, display order and visibility. A new presentation starts inactive. Select تصویر ثابت for new keys. Upload validated artwork or allow a text fallback. Use the existing keys jewelry, home, electronics, fashion, beauty, sports, bags and gifts for overrides. Creating an override replaces that default. Set features deliberately before saving. Navigation and homepage switches are independent. Original motion requires one of the eight built-in keys.
2. In محصولات add a draft with a unique slug, title, category, summary, descriptions and optional SEO fields. Use the allocator for new codes. A simple product has one sellable item. For variable products define attributes and distinct value combinations before pricing each row. Enter descriptive specifications separately. Save before checking readiness. Readiness evaluates the saved record, and publishing alone does not enable sales.
3. Upload JPEG, PNG or WebP files. Set order numbers and one shared primary image. Variant images supplement the shared cover. Add Persian alternative text and English where available. Check the gallery after saving. Deletion requires the existing confirmation and cannot remove the only required cover. Avoid sensitive images because public storage URLs can be read directly.
4. Open محتوای انگلیسی کاتالوگ and filter نیازمند ترجمه. Complete the translated title, optional populated descriptions, SEO, category, specification labels and image alternatives. Check variant value translations separately. Missing English fields fall back to Persian. Use پیش‌نمایش محصول in both directions. The saved private view disables shopping.
5. Choose ایجاد نسخه مشابه and confirm once. The copy has new IDs and SKUs, zero stock, independent files, no inherited campaigns and selling disabled. Open another confirmation only for another intended draft. A stale ticket requires a fresh preview.
6. Use انتشار محصولات, بازگشت به پیش‌نویس or بایگانی محصولات. A mixed return containing authorized archived products waits for confirmation before writing anything. Restoration needs catalog.restore_archived_product and change access. Restored drafts remain selling-disabled. Publish separately after review. Read skipped counts and history. Prefer archiving when historical links matter. Never reuse retired SKUs.

## Stock and price

Use the stock list linked from عملیات فروشگاه. Search by product ID, title or SKU. Check physical, reserved and available units before entering an absolute new stock quantity. Set the low-stock threshold for each item. Existing changes require دلیل تغییر. Confirm a regular price change and check active promotions. Prices are integer Toman. Reservations are not deductions. A verified purchase consumes physical stock once. Inspect تاریخچه موجودی و قیمت by SKU, order or operation. Correct mistakes with a new explained entry. Existing pre-ledger stock has no invented history.

For bulk changes use [Catalog CSV](catalog-csv.md). Preview the complete upload, check counts, IDs, old and new values and expanded text, then confirm once. If stale, re-export and reconcile. Do not edit the signed ticket. Only trusted superusers can use this workflow.

For storage review a maintainer can run `uv run --locked manage.py catalog_media` read-only. Unknown ownership requires manual review. The optional --generate mode writes missing renditions and must only run in an authorized media environment. Never remove files based solely on this report.

## Daily order and support workflow

- Start at عملیات فروشگاه. View unresolved payments, outstanding fulfillment, draft products, missing gallery/item counts, English gaps and moderation. Commercial totals use production evidence only. The period is based on Tehran verification dates. Current queues include simulated activity. Shipping is included in totals and displayed separately. Categories reflect present links. Missing links remain unattributed. No profit estimates are inferred.
- Find a customer through authorized account search or use the mobile number in order search. Verify the reference and saved address. Use یادداشت داخلی پشتیبانی for a minimal support note. Keep sensitive details out of free text. In review moderation inspect the submitted revision before approving, rejecting or replying.
- Confirm paid orders, progress through processing, record tracking, record the carrier as شرکت حمل‌ونقل in the order desk, then ship and deliver. Check history after each action. An unpaid order cannot be advanced as paid. Use cancellation only where permitted by the existing pending-order workflow.
- For a timeout inspect payment environment, reference, response and attempt ID. Only configured mock attempts can be rechecked here, with explicit confirmation. Escalate production or ambiguous cases. Never manually mark paid. Simulated notification events are local receipts only. No message was sent. No real SMS retry action is available.
- Record درخواست مرجوعی, درخواست لغو or بررسی بازپرداخت with an internal explanation. Review the specific request and give a reason for approval or rejection. A decision does not return stock, cancel a paid order, issue funds or mark an external refund complete. Final policies and real refund evidence remain owner decisions.

## Store and access

Use تنظیمات فروشگاه for display name, description, contact, support, address, business hours, social link and announcement. Leave unknown content blank. توقف خریدهای جدید stops new orders and payment attempts. Previously initiated payments remain verifiable. Add new policy revisions as drafts. To release an approved revision create a new entry with انتشار این نسخه and publication permission. The latest published revision remains visible while drafts are prepared. Never enter provider secrets. Keep existing Persian URLs. Admin slug edits redirect directly to the current public detail page. Avoid reusing old slugs.

Grant the minimum model permissions. View product permits private preview and adding a duplicate also requires add product. Adjustments require the applicable variant access. Grant view commercial change only for audit access. Dashboard entry requires view order and payment attempt. The desk also needs view operational event. Notes require change order and add event. Decisions require orders.decide_request, simulated verification requires orders.recheck_payment, and policy publication requires store.publish_policy. Do not share superuser accounts.

## Reusable workflow checklist

The owner completed 42 checks with no requested corrections. The [accepted results](phase-6-acceptance.md) are the record of that review. The following exercise is available for future training.

In the isolated workspace verify each workflow once.

- [ ] Create a department, enable it, then check both menus on desktop and phone.
- [ ] Create simple and variable drafts. Review bilingual fields, primary image and preview. Duplicate and compare identities.
- [ ] Adjust stock and price with reasons, review history, then preview and confirm one CSV batch.
- [ ] Publish a fixture, archive it, cancel a mixed restoration, then confirm restoration and verify selling remains off.
- [ ] Use simulated authentication and checkout. Check one deduction and one paid order, tracking and fulfillment.
- [ ] Inspect a pending payment, a support note, a return decision and a review. Check that simulated sales do not increase production revenue.
- [ ] Save a draft policy and verify it stays private. Publish an isolated test revision. Try suspension and review mobile and desktop announcements.
- [ ] Check restricted staff access and Persian labels. Record any unclear steps without changing real inventory.
