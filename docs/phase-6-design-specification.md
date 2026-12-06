# Phase 6 — Checkout and reservations

Implementation recovery from Step 93; owner acceptance pending. Orders hold customer/address/shipping JSON snapshots, protected variant items, independent payment/fulfillment state, UUID idempotency and PK-derived GJ-ORD reference. Integer Toman totals: original merchandise minus discount plus shipping. City override wins over province; disabled/missing destination blocks, free threshold uses discounted subtotal. No commercial rates seeded.

Checkout uses authenticated profile, address selection/edit, shipping and review pages; server session stores reviewed digest and token. Confirmation locks customer, product IDs ascending, variant IDs ascending, recalculates quote and creates order/items/reservations/history then clears converted cart lines atomically. Reservation availability subtracts active unexpired rows from physical stock. Expiration command `expire_orders --dry-run` reports eligible orders; omit flag to reconcile. Pending unpaid orders may transition to cancelled or expired, releasing reservations; repeated release is idempotent. No paid/fulfillment advancement exposed. Phase 7 must implement mock, Zarinpal sandbox and explicitly authorized production provider, verified external payment, amount matching, reservation consumption and reconciliation; no external calls in Phase 6.

Initial UI reuses account/shopping components, native forms and confirmation dialog. Admin snapshots read-only, cancellation action permission-gated. Remaining hardening: database-enforced snapshot immutability, complete admin lifecycle and reservation display/filter coverage, shipping configuration concurrent edits, stronger quote progression, full concurrency and browser matrix, Jalali dates. Do not treat this partial implementation as accepted.

## Transactional hardening continuation

Migration orders.0002_history_protection adds reversible PostgreSQL row triggers rejecting historical DELETE and commercial UPDATE, including QuerySet.update and bulk updates. Order lifecycle/notes/tracking and reservation state remain writable; application services/admin permissions govern these fields. TRUNCATE and privileged schema owners are outside this protection boundary (test flush uses TRUNCATE). Checkout locks customer, shipping tables in SHARE mode, products and variants ascending. Shared shipping locks coexist across checkouts; table DML conflicts, including insertions of absent overrides. This trades brief shipping-admin write delay for consistent configuration without serializing checkout against unrelated checkout. Quote includes customer/address IDs, named variation attributes and configured fee/threshold. Durable retry precedes current profile checks; session quote additionally binds customer/address. Full payment lifecycle deferred, no payment override implemented.

Scope-freeze additions: Jalali display for contemporary shop dates using local timezone and existing Persian digit formatter; paid fulfillment transitions pending→confirmed→processing→shipped→delivered require change permission and tracking for shipment. Payment success remains unexposed. Admin inventory list uses annotated reservations, not per-row reservation queries. Production least-privilege DB role must not have TRUNCATE/schema privileges. See verification for remaining gaps.

Step 94.5 recovery: checkout UUIDs are validated as UUID objects at the service boundary. Customer row lock precedes transaction-scoped advisory lock using signed first 64 UUID bits; a second durable lookup follows acquisition. Full UUID uniqueness and owner/digest checks remain authoritative; lock-key collision only serializes unrelated tokens. Shipping and product/variant locking follow. Admin actions explicitly require change permission in addition to lifecycle service checks. Session-based CSRF stays intact. No payment work.

### Step 94.6 administration and localization

Order administration separates customer, delivery and commercial snapshots from operational notes/tracking, payment/fulfillment and reservation information. Item and history inlines are read-only. Order-reference search accepts displayed Persian digits; active-reservation filtering uses an EXISTS annotation. Product stock presentation aggregates annotated variants; the variant list uses the same reservation-aware calculation. The existing paid-only lifecycle services and permission checks remain authoritative. Tracking is currently mandatory for the shipped transition, an implementation decision rather than a universal shipping policy.

Jalali display uses a contemporary 33-year arithmetic cycle and explicit Asia/Tehran timezone conversion, without changing stored UTC timestamps. Reference cases currently establish selected dates in 2021–2025, not a fully certified continuous calendar range; distant historical/future dates are not guaranteed. Reservation creation is represented by the atomically created order timestamp.

The PostgreSQL history guard is public.gj_protect_order_history(), with four application triggers. The isolated reversal audit compares public-schema tables/index names, constraint definitions, ordinary function definitions and noninternal trigger definitions, excluding migration bookkeeping row contents and PostgreSQL internal objects.

Step 94.6.4: the supported display-date interval is Gregorian Tehran-local
2000-01-01 through 2100-12-31, verified at one UTC-noon instant per day
against Node 24.22.3 ICU 79.1 Persian calendar (ECMA-402 Intl.DateTimeFormat,
explicit persian calendar and Asia/Tehran zone). This is agreement with ICU's
arithmetic Persian calendar convention, not astronomical or future official
calendar certification. Existing independent reference dates and midnight
tests remain. No production calendar code or dependency change was necessary.
Expired but unreconciled reservations display their effective expired state
(including pending release) in order and reservation administration without
changing stored state or availability calculations.

Step 94.7.4.4: normal GET to checkout review checks the existing session quote
for a committed order matching token, customer and digest before progression
validation. It redirects to that order without creating anything. Otherwise
normal review/reconfirmation applies. Selecting a delivery address clears the
previous quote as before. Persian guidance links to order history and explains
revisiting review before resubmitting if the response is uncertain. No token
is placed in a URL; existing POST replay and ownership checks are unchanged.

Step 94.7.5: checkout confirmation errors are emitted globally only when
the fresh review does not already render the identical persistent inline
error. Other notifications remain unchanged. Checkout scoped containment,
wrapping and address-choice effective targets reuse existing component
styles. Responsive and assistive-technology execution remains pending.

Step 94.7.5.2: invalid server-rendered checkout forms opt into a one-time
first-invalid-field focus enhancement on page load. Existing Django label,
error-ID and describedby semantics remain authoritative. Native validation
and no-JS forms retain normal behavior, and province/city enhancement
does not deliberately move focus. Browser and assistive-technology
verification remain separate from source-level semantics.

Step 94.7.5.9/11: Save is the first submitter on both address forms;
the explicit formnovalidate geography fallback remains available without
JavaScript or after fetch failure, and is hidden and disabled during
successful enhancement. Owner-approved hybrid verification uses real Tab
navigation, label and focus checks, keyboard entry/correction/submission
and Playwright select_option only for functional native province/city
selection. Physical keyboard opening and commitment of native choices
remain mandatory manual acceptance; no claim of fully keyboard-only
automated verification. Isolated reproduction supports an environment-specific
limitation of the tested automation sequence, not universal browser behavior.

Step 94.7.6: historical hardening gaps above are superseded by the final
verification matrix in phase-6-verification.md. Owner-local Chrome 43 passed
and responsive 80/80; fresh PostgreSQL 242 passed. Physical keyboard (0/25)
and actual screen-reader acceptance remain pending. No payment integration,
real rate policy or production privilege changes authorized. Final technical
review, owner-development migration and manual acceptance remain separate.
