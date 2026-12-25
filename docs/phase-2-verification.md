# Phase 2 verification and acceptance

## Regression coverage

| Requirement | Automated assertions |
|---|---|
| Canonical mobile, no early registration, protected redirect, optional profile | The customer sign-in test uses Persian digits, checks that the account is absent before verification, checks a masked mobile and a keyed digest, verifies the session rotates, and checks homepage fallback. Safe-destination tests cover external paths and retry/admin routes. The profile test changes a name and confirms submitted mobile changes have no effect. |
| Separate authentication, permissions, and CSRF | One CSRF-enforcing Django client per staff role exercises both logins together. It checks both cookie IDs, rejects crossed tokens and a copied customer session ID, checks storefront authority and password preservation, and logs out of each context independently. The inactive-account test verifies no session identity is returned for a valid OTP. The Phase 1 password and Persian admin assertions remain. |
| Expiry, replay, throttling, and delivery | Tests exercise exact expiry, per-challenge attempts, cross-resend failures, cooldown, mobile and network send limits, old codes after resend, and the closed challenge after SMS delivery fails. Production-mode console dispatch is refused. OTP cleanup tests check dry run, active challenges, and recent counters. |
| PostgreSQL concurrency | Separate connection threads assert single consumption of one challenge, one user after two concurrent valid challenges, one send when two requests contend for a network slot, and one default address when two address saves race. |
| Geography and ownership | Tests cover empty and inactive geography, AJAX results scoped to the province, the form-submit fallback, mismatched province/city rejection, edit preselection, invalid-form selection retention, cross-owner edit/delete rejection, and default promotion. |

## Baseline and acceptance

The owner verified the original Phase 2 build locally with all 23 migrations applied and all 41 tests passing in 0.55 seconds. The owner also reported successful Ruff lint and formatting for 42 files, lockfile, Tailwind and font, Django system, migration consistency, whitespace checks and development server startup. Those results precede the Phase 2.1 changes.

The managed session collected 56 tests. All 31 database-independent cases passed. The PostgreSQL run stopped before executing its first case because the session could not access the local PostgreSQL port. Docker Compose configuration validation passed, while the managed session could not access the Docker Desktop socket. Ruff, the Python lockfile, Django checks, Tailwind and font build, JavaScript syntax, Django static discovery and Git whitespace checks passed. The migration dry run found no model changes and could not read applied migration history.

A database-free HTTP smoke check using in-memory sessions rendered both login pages, confirmed distinct cookie names and paths, rejected crossed CSRF tokens, and served the generated stylesheet and Arabic font with HTTP 200. This check does not exercise PostgreSQL authentication or a live browser.

Use the [README local commands and browser checklist](https://github.com/samansmd94/AWIM_onlineshop/blob/8b537ef20315ca2c9c8b7144b7206427f112ac6e/README.md#phase-21-local-verification) before acceptance. The Phase 2.2 acceptance record below supersedes the earlier outstanding local migration and manual verification checks. The project still requires a verified production geography dataset and production SMS service.

## Phase 2.2 verified results

The owner verified Phase 2.1 with 56 passing PostgreSQL tests, four passing
concurrency tests and 37 of 39 passing browser checks. Those browser results
precede Phase 2.2.

The recovered managed session passed all 76 tests against PostgreSQL, including
34 database-marked cases and the four existing concurrency tests. The
database-independent selection passed all 42 cases. Twenty added cases cover
customer, staff and superuser reauthentication, replay, hourly counters after
logout, cross-session cooldown, legacy closed challenges, retry timing,
read-only diagnostics, postal normalization and address edits, the city
fallback markup, CSRF, confirmation routes, one-time logout feedback, admin
message isolation and escaped toast rendering. The existing challenge race
test additionally asserts durable consumption. HTML assertions do not test
JavaScript interactions.

Django checks, migration consistency, Ruff lint and formatting, the offline
uv lock check, Tailwind and font build, Node syntax, Compose configuration and
Git whitespace checks passed. The PostgreSQL development migration plan and
SQL show only the nullable column addition. Tests applied the migration to
their separate test database. The migration was pending on the development database during that session. A read-only audit found one address and zero malformed postal codes.
Docker socket access was denied. Playwright was unavailable and manual acceptance followed.

The prior live superuser OTP restriction remains unexplained. The generic
message covered several independent limits and there is no snapshot from the
failed request. Use the [local diagnostic and browser checklist](https://github.com/samansmd94/AWIM_onlineshop/blob/8b537ef20315ca2c9c8b7144b7206427f112ac6e/README.md#phase-22-local-acceptance)
if it recurs.

## Final Phase 2 acceptance

The owner reported **31 of 31 Phase 2.2 manual browser checks passed** with no remaining issues. The checks covered superuser OTP issuance and verification, storefront and admin privilege separation, immediate reauthentication, cross-session cooldown and Persian retry messages. The owner also confirmed logout confirmation, cancellation, Escape, focus restoration and the no-JavaScript page. One-time logout feedback, dismissal, admin session preservation, and profile and address notifications passed. Automatic city selection, hidden refresh controls with scripting, the no-JavaScript fallback, and preserved address selections passed. Postal validation passed for ten-digit values, Persian and Arabic normalization, leading zeros, malformed input rejection and address editing.

The closure session independently verified that development PostgreSQL lists accounts migrations 0001 through 0005 and shipping migrations 0001 through 0002 as applied. The migration plan is empty and the model consistency check found no changes. The full PostgreSQL suite rerun passed **76 tests in 1.13 seconds**, including the four concurrency cases. The original superuser OTP restriction remains historically unconfirmed.

Phase 2 is closed at commit `48dcdce`. The [outstanding requirements](development-roadmap.md#outstanding-requirements) remain open.
