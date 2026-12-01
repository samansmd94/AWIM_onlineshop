# Development roadmap

| Phase | Scope |
|---|---|
| 0 | Architecture and approval |
| 1 | Environment, settings, assets, custom user, Persian admin labels, domestic mobile migration, documentation and tests. Closed at baseline commit `b7e2b27` |
| 2 | OTP using existing domestic mobile identifiers, development SMS, profiles, geography foundation and addresses. Accepted. Final Git commit pending |
| 3 | Catalog, SKU inventory and pricing, discounts, storage, administration, 100 demo products |
| 4 | Obtain visual approval covering homepage, cards, product detail, cart, auth, desktop/mobile navigation, typography, tokens, spacing, forms and motion. Then implement storefront, discovery and notifications |
| 5 | Cart, guest cart merging, wishlist, saved items and HTMX |
| 6 | Shipping rules, checkout collection of missing required customer and delivery information and reuse of saved details, reservations, orders, history and fulfillment |
| 7 | Mock payments, verification, reconciliation and verified Zarinpal integration when available |
| 8 | Reviews, account improvements, related products and draft informational pages |
| 9 | End-to-end, security, accessibility, performance and SEO verification |
| 10 | CI completion, deployment preparation, backups and launch review |

At each gate report files, migrations, dependency changes, commands and verified results, manual checks, security, limitations, commit message and proposed next phase. Work directly in the repository and record which checks ran in the managed session and which were verified locally by the owner. Wait for explicit approval before starting the next phase.

## Outstanding requirements

- Integrate a production SMS provider and obtain complete, verified Iranian province and city data.
- Audit deployment postal codes before adding a database format constraint.
- Schedule OTP cleanup using the existing retention command.
- Add automated browser testing with Playwright.
- Merge guest carts in Phase 5 and collect missing required customer and delivery information in Phase 6 checkout.
