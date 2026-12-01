# Database design

Phase 1 creates accounts.User in accounts/0001_initial. Its unique mobile identifier is an 11-character domestic ASCII string in the form `09xxxxxxxxx`, matching `^09[0-9]{9}$`. Username is absent. Django's password and permission infrastructure stays available for staff. Migration `0002_localize_user_labels` changes the Persian model labels in migration state. Migration `0003_domestic_mobile` converts legacy international values before narrowing the field, then installs the domestic database constraint. Phase 2 reuses domestic identifiers for OTP and verification.

| Planned relationship | Integrity |
|---|---|
| User → OTP challenges and addresses | Opaque challenges, keyed code digests, expiry and atomic use. One default address per user |
| Province → cities → addresses and shipping rules | City or province rule scope, deterministic precedence |
| Category → products → SKUs, images, offers | SKU owns price and stock, with one default SKU for a simple product and unique option combinations for variants |
| User → cart, favorites and saved items | Unique customer cart, unique cart/SKU, customer/product and customer/SKU pairs |
| User → orders → lines and reservations | Customer-scoped checkout key, immutable snapshots, positive quantities and bounded reserved counts |
| Order → attempts, shipment and history | Unique provider references, idempotent transitions, recorded fulfillment and reconciliation |
| Delivered order line → review | One review per customer/product, 1–5 rating, public aggregates from approved rows |

Protect commercial history from routine deletion. Use snapshots to retain historical delivery, contact, SKU, price, discounts, shipping and totals. Lock SKUs in stable order for reservations, release and deductions. Do not hold database transactions across provider calls.

## Phase 2 additions

The shipping app introduces provinces and cities. A city name is unique within its province. An address references an owner and a city, with a conditional unique index for the owner's default address. Accounts adds OTP challenge, lock scope, and failed verification tables. Challenge rows retain timestamped send attempts and contain a keyed code digest. Failure rows record mobile-scoped verification failures independently of the challenge lifecycle. The two additive migrations preserve the three Phase 1 accounts migrations and their data.

Phase 2.1 adds active flags to provinces and cities through `shipping.0002_city_is_active_province_is_active`. Existing records default to active. Existing addresses retain their references. Province membership is derived from the city, with form validation checking both selections against active shipping geography.

Phase 2.2 adds nullable `OtpChallenge.consumed_at` in
`accounts.0005_otpchallenge_consumed_at`. Historical rows stay null and retain
their existing closure state and contribution to rate limiting. The migration
adds one column and does not backfill or delete challenge records.

Model and form validation enforce the postal-code format. A database constraint remains pending deployment data audits.
