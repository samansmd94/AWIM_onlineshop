# Requirements

Green Jewelry (گرین جولری) is a Persian RTL single-vendor fashion jewelry shop for Iran. The MVP supports 100 distinct local demo products, simple and variable SKUs, offers, normalized search and filters, responsive listings of 20 products, product galleries, guest cart, OTP-only customer access, delivery addresses, checkout and simulated payment, order history, favorites, saved items, and moderated verified reviews. Staff use Django admin with password authentication.

All customer-facing and administration-facing interface text must be in Persian unless the owner explicitly approves an exception. This includes application and model labels, form labels, validation messages, navigation, buttons, notifications, and status descriptions. Keep internal Python and database identifiers, technical documentation, and developer-facing code in English.

Use Persian digits and Jalali dates for display, timezone-aware timestamps, and fixed integer Toman values. Reserve inventory for 20 minutes by default. City rules override province rules. Free-shipping thresholds use discounted merchandise subtotal. Block checkout if no rule applies. A delivered purchase enables one 1–5 star review per customer per product. Publish and aggregate approved reviews only.

Store Iranian mobile numbers as unique 11-character ASCII strings in domestic form `09xxxxxxxxx` (`^09[0-9]{9}$`, for example `09123456789`). Reuse the accounts mobile normalizer for account and Phase 2 authentication input. Convert to international format only at an SMS provider boundary when required.

OTP defaults are five digits, 120 seconds of validity, 60 seconds between sends, five sends per mobile per hour, 20 per network key per hour, five attempts per challenge, and 10 failed verifies per mobile per hour across challenges. Limits and reservation duration are configurable. Resending preserves accumulated failures. Console SMS and mock payments are development only.

Use selective glassmorphism with graceful fallback, self-hosted fonts and icons, accessible navigation and forms, and explicit Phase 4 visual approval. Legal and contact content requires owner approval before launch. Production requires real SMS, verified Zarinpal configuration, approved policies, verified geographic coverage, and deployment security review.
