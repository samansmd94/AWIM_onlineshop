# Phase 5 — Shopping design specification

Preserve the approved Phase 4 editorial luxury storefront, Persian RTL,
Vazirmatn, Persian digits, Toman, local SVG icons and semantic color palette:
ivory #F7F5EF, sage #E6EEE5, brand green #4B6858, forest #234638,
gold #C2A36B, earth #4D4730. Use restrained shadows and glass only where useful.

The supplied Hanno, Anima, Aurelia, Kintsugi, mobile shopping and Persian
references guide an original interface, not a reproduction. Desktop cart:
active items on the right (approximately two thirds), sage merchandise summary
on the left; mobile: stacked rows, summary followed by saved items, no extra
fixed shopping bar. Show square photographs, variant details, current and
original prices, quantities, subtotals, availability, remove/save controls and
clear confirmation. Summary shows units, gross merchandise, discounts and
effective merchandise only. Shipping and final payment belong to checkout;
continue shopping is functional. Saved items never contribute to active totals.
Wishlist reuses the storefront cards with selected hearts and eligible purchase
actions. Provide Persian empty/error states, generic unavailable entries for
hidden merchandise, keyboard support, focus, reduced motion and no-JS forms.

Quantity and pricing are server-authoritative; no reservations, coupons,
shipping calculations, checkout, orders, payments or new photography.
Guest cart is session-backed; customer shopping persists in PostgreSQL.
Authentication is required for favorites and saved items; login merges guest
cart with durable idempotency. Preserve customer/admin session isolation.

Acceptance requires actual browser checks at 320, 375, 390, 768, 1024,
1280, 1440 and 1920 px, including touch targets, overflow, summary,
saved items, wishlist and confirmation. Capture actual screenshots where
supported; do not substitute mockups. See phase-5-verification.md for evidence.

Continuation: 145 isolated PostgreSQL tests passed; authenticated merge retry and feedback reinitialization implemented. Remaining acceptance and verification gaps are itemized in the Phase 5 verification report.

Cart layout correction: directly served shopping stylesheet, eight cart widths measured, and 154 PostgreSQL regression tests passed. See Phase 5 verification for remaining gaps.

Shared notifications now auto-dismiss after three seconds for every message
level with manual accessible close button; no-JS messages remain readable.
Wishlist retains the existing responsive storefront grid.

Phase 5.1: server-resolved automatic variation selection, serialized automatic cart quantities, variant-preserving cart links and shared editorial button styles. See docs/phase-5.1-verification.md for 163-test result, browser evidence and remaining acceptance gaps.

Phase 5.2: owner Phase 5.1 acceptance 29/29; automatic OTP submission with inline server errors and safe status reconciliation, shared logout button and modal focus management. See docs/phase-5.2-verification.md. Phase 5 remains open.

Phase 5.3: owner verification 51/51 across 5.1 and 5.2; compact logout relocated to hamburger, categories collapsed on menu opening. Final isolated suite 167 passed. See docs/phase-5.3-verification.md for exact evidence and limitations.
