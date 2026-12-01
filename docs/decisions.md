# Architectural decisions

| Approved choice | Alternative and reason |
|---|---|
| Django SSR modular monolith | A separate SPA or service topology adds build, API and operational complexity for the MVP |
| Custom AbstractUser with phone identity from first migration | A user profile tied to Django's username model would leave two identities and make future migration harder |
| PostgreSQL shared state | SQLite does not provide equivalent locking behavior. Redis and Celery add deployment requirements before measured need |
| SKU as sellable unit, integer Toman | Product and SKU prices would duplicate authority. Floating point is unsuitable for exact totals. Convert currency at the verified gateway boundary |
| Order snapshots and reservations | Live links alone cannot preserve history. Reserve before redirecting, reconcile late verified payments, and avoid network calls inside transactions |
| Docker Compose for local PostgreSQL | Native PostgreSQL can be used explicitly. Compose limits host-wide installation and aligns the major version |
| Django storage abstraction | Local storage serves the MVP. Provider-specific storage calls would couple catalog operations to infrastructure |
| Library-first toasts in Phase 4 | Evaluate Notyf for RTL, Django messages, HTMX, accessibility, CSP, safe text and local assets. Propose an alternative before implementation if it fails these checks |

## Persian administration labels

Use Django's existing admin site for Persian branding and the dashboard heading.
Set the display name for accounts in its app configuration and the user names
in model metadata. Keep the existing app label, model, database identifiers, and
admin URLs. Django's Persian catalog handles built-in labels where translations
are available. Mark project-owned labels for translation and provide Persian copy.

Migration `accounts.0002_localize_user_labels` records singular and plural model options in
migration state. It has no schema or data operations. The initial migration is
preserved.

## Domestic mobile identity

Use the domestic form `09xxxxxxxxx` as the database and authentication identifier. Normalize
domestic, `+98`, and `0098` input, including Persian and Arabic digits and
ordinary spaces, before looking up or creating an account. Retain the database
unique constraint and enforce the canonical format with a database check.
Convert to international format at an SMS provider boundary when required.

The atomic migration preflights existing mobile values and reports invalid or
colliding account IDs without including phone numbers. It converts the existing
values before reducing the field length. Reversal widens the field first and
restores the original international representation.
