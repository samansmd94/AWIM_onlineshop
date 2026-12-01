# Architecture

The approved architecture is a modular monolith. Django templates serve full pages and reusable HTMX fragments. Standard navigation and forms are available for critical actions. Configure separate development, testing, and production settings. PostgreSQL owns persistent data, sessions, and future shared OTP counters. Redis and Celery are deferred.

| Boundary | Ownership and dependencies |
|---|---|
| core | Generic formatting and shared template infrastructure |
| pages | Homepage and information. Reads catalog and genuine sales summaries |
| accounts | User, OTP and profile. Addresses depend on shipping geography. OTP calls notifications |
| notifications | SMS adapter interface and implementations |
| catalog | Categories, collections, products, SKUs, images, pricing and stock |
| cart | Guest session cart and persistent customer cart using catalog SKUs |
| wishlist | Product favorites and saved SKU quantities using cart restore services |
| shipping | Geography and deterministic shipping quotes |
| orders | Checkout, snapshots, reservations, fulfillment, shipment and history |
| payments | Attempts and provider verification. Calls explicit order transitions |
| reviews | Delivered purchase eligibility and moderation, using orders and catalog |

Only accounts is a project app in Phase 1. The root route provides a small RTL foundation page, with shared header and footer. Django admin uses password authentication with the canonical domestic mobile identifier `09xxxxxxxxx`. The built-in admin has Persian branding, a Persian dashboard heading, and localized accounts and user labels. Product media will use Django's storage abstraction, with demo assets separate from uploaded media.
