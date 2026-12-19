# Green Jewelry development rules

Green Jewelry is a single-vendor Persian fashion jewelry shop for Iran. Build it as a Django 5.2 SSR modular monolith with PostgreSQL 17, Tailwind v4, and HTMX where useful. Prefer Python 3.14 and use 3.13 if required by compatibility. Use uv and npm lockfiles and verify compatibility before updating them. Prefer Docker Compose for development PostgreSQL.

Use RTL layouts, Persian display digits and Jalali dates in Asia/Tehran for Persian. The owner-approved English storefront uses LTR, Latin digits and Gregorian dates in the same timezone. Keep integer Toman internally in both languages and keep the administration Persian. Keep CSS and JavaScript in dedicated assets and use shared template components. Preserve ordinary links and form submissions for critical workflows. Use Django storage for catalog media and separate demonstration assets from staff uploads.

All customer-facing and administration-facing interface text must render in Persian by default unless the owner explicitly approves an exception. Write new interface messages in English source code using Django gettext, lazy gettext, translate/blocktranslate, or the JavaScript catalog as appropriate. Maintain Persian translations in locale/fa/LC_MESSAGES/django.po and djangojs.po and regenerate their compiled catalogs when changing messages. Preserve stored business content, identifiers, historical records, and intentional Persian normalization and typography. Keep internal Python and database identifiers, technical documentation, and developer-facing code in English.

Store Iranian mobile numbers as unique 11-character ASCII strings in domestic form `09xxxxxxxxx` (`^09[0-9]{9}$`, for example `09123456789`). Reuse the accounts mobile normalizer for account and Phase 2 authentication input. Convert to international format only at an SMS provider boundary when required.

Keep HTTP handling in views, validation in forms and models, and complex transactions in explicit services. Use swappable user references and preserve the custom user in accounts' first migration. Keep SKU pricing and stock within catalog, shipments within orders, and provider verification within payments. Document important choices in docs/decisions.md.

Use secure defaults, environment-managed secrets, owner-scoped queries, CSRF, password-based staff authentication, and sanitized logs. Validate payment and inventory changes on the server. Development providers must fail closed in production. Run Ruff, pytest, and migration checks. Use PostgreSQL for database and race tests and Playwright for critical browser workflows. Record actual verification and blockers.

Inspect existing code before editing. Implement only the explicitly approved phase. Stop after the phase report and wait for approval. Phase 4 also requires explicit visual design approval. Do not delete databases or migrations, push commits, or deploy publicly without approval. Update requirements, architecture, schema, roadmap, decisions, and progress as changes warrant. A phase is done after implementation, verified checks, documented limitations and manual verification, and owner approval.

## Repository and verification workflow

- Implement directly in the actual `AWIM_onlineshop` repository. Create standalone patches only on explicit request. If repository write access becomes unavailable, report the blocker and stop.
- Use `uv run --locked` for Python and Django commands. Use the project environment and avoid relying on bare `python`.
- Run all available automated checks in the current session. Report PostgreSQL, Docker, and Git permission blockers and provide exact commands for any necessary local verification. Attribute owner-run results to the owner and record blocked checks as unverified. Run database and race tests on PostgreSQL.
- Wait for explicit approval before starting another phase. Respect workspace security restrictions.
