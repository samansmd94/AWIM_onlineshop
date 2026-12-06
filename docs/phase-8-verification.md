# Phase 8 — Reviews and ratings (Steps 102–106)

**Final status:** Phase 8 implementation, migrations, automated checks and owner acceptance are complete. Git checkpoint pending owner execution; Phase 9 awaits separate authorization. The historical sections below record status at the time of execution; the final Step 106 closure supersedes all earlier pending statements and the delivery-based eligibility rule.

Implementation checkpoint: main, 497d33e, initially clean. Owner acceptance,
development database migration and final Git checkpoint remain separately controlled.

## Architecture and policy (final eligibility updated at Step 105.2)

Review is unique by customer and product. It references an immutable order item.
ReviewRevision stores customer-authored content and rating (1–5); one pending
revision is permitted. Review.published is the public revision pointer. Approval
replaces it atomically; rejection leaves the old approved version public. Withdrawal
clears the pointer, supersedes pending/public revisions and retains the identity.
Resubmission uses the same identity. ReviewModerationHistory is append-only;
ReviewReply is an append-only sequence per revision (empty latest reply removes it).
Staff moderation requires change_review. Customer mutations use CSRF-protected POST.
Published content is escaped plain text. Public name uses the historical first name
and surname initial only; no order or contact information is rendered.

Eligibility checks owner, historical product ID matching variant product, paid order,
permitted fulfillment (pending, confirmed, processing, shipped, delivered), verified matching IRT payment and consumed reservations for
every order line. New submissions and edits require a published product; archived
products cannot be reviewed. Public eligibility requires at least one qualifying purchase. Refunding one purchase does not suppress a review while another valid purchase remains. Losing the last qualifying purchase clears the public revision pointer and records a system invalidation event. Later purchases restore eligibility but never automatically restore publication. Original evidence remains immutable; submission, approval, restoration and alternative-evidence events record additional purchase evidence in append-only history. Archived products remain withdrawable.
No payment or stock record is changed by reviews. Helpful votes and images excluded.

Public ratings derive from the approved revision pointer, not cached product fields.
Catalog lists annotate counts and averages using correlated SQL subqueries. Detail
uses grouped distribution and paginated reviews with prefetched replies.
Account lists use EXISTS for deduplication, paginated records and prefetched images.

## Migrations

- reviews.0001_initial: four tables, foreign keys, unique customer-product and
  conditional pending revision, rating and lifecycle constraints.
- reviews.0002_history_guard: PostgreSQL triggers preventing historical deletion,
  changes to identity/customer content, and invalid public pointers on review update.

- reviews.0003_reviewmoderationhistory_evidence: nullable protected evidence reference.
- reviews.0004_alter_reviewmoderationhistory_actor: permits actorless system events.
- reviews.0005_eligibility_invalidation: PostgreSQL order/reservation update triggers, publication invalidation and alternative evidence audit.

The schema dependencies are catalog.0001_initial, orders.0001_initial and swappable
user migration, because those define the referenced tables; the runtime requires
the fully migrated Phase 7 schema. The guard depends on reviews.0001_initial.
No existing table data or media is rewritten.

## Historical owner-local acceptance instructions (before migrations; superseded)

Use the existing development database and server, not a separate manual server.
Follow the protected backup and isolated restoration rehearsal in
docs/phase-7-verification.md before applying any migration. Record counts/fingerprints
of existing accounts, catalog, orders, payments and reservations before and after.
Inspect the migration plan; only after explicit Phase 8H authorization run:

```bash
uv run --locked python manage.py migrate --plan --settings=config.settings.development
uv run --locked python manage.py migrate --settings=config.settings.development
uv run --locked python manage.py showmigrations reviews --settings=config.settings.development
uv run --locked python manage.py check --settings=config.settings.development
```

Confirm all five review migrations applied, old records unchanged, no fabricated reviews,
and no pending migrations. Do not alter payment mode or provider settings.

Focused isolated browser command:
```bash
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k phase8_review
```
Four cases selected, 48 deselected. Managed Chrome launch failed with SIGABRT/EPERM;
browser assertions have not been executed successfully.

Historical manual acceptance checklist: verify guest/ineligible denial, verified purchase action,
rating-only and optional text submission, pending privacy, administrator approval,
public abbreviated identity and reply, edit/rejection/reapproval behavior, withdrawal
and resubmission, search/category product ratings, mobile account and detail layout,
keyboard and no-JavaScript submission, and cross-customer isolation.

Phase 7 genuine external Zarinpal sandbox verification and production payment
restrictions remain unchanged. Phase 9 comprehensive accessibility and performance
audit remains outstanding.

## Actual verification

- Full isolated PostgreSQL regression: 313 passed in 18.67 seconds.
- Focused review concurrency: 3 passed, 13 deselected in 0.91 seconds.
- These are overlapping selections, not additional unique tests.
- Django checks: zero issues. Migration consistency: no changes detected.
- Ruff lint and format: passed (140 files formatted). Tailwind build: passed.
- Browser collection: 49 total; one new lifecycle case selected.
- One earlier overlapping browser/backend execution collided with the test database;
  sequential regression corrected this. A migration dependency issue revealed by the
  existing reversal test was corrected using the minimum schema dependencies.
- Query count assertion confirms one SQL query for annotated product rating lookup.
  Step 103.1 scaling results are recorded below. The browser lifecycle case includes staff approval, reply,
  reapproval and withdrawal; no-JavaScript review-specific execution remains pending.
- No original database migrations, staging, commit, deployment or payment activation.

## Step 103.1 — Historical presentation and verification

Purchased attributes come from the immutable original order item for published and
submitted reviews, and the selected qualifying purchase for the form and awaiting
cards. No current catalog attribute values are substituted. Awaiting cards select
the latest authoritative delivered status event, then descending order and item IDs.
Missing historical dates or attributes are omitted. Date display uses the existing
Jalali formatter. Review identity and historical evidence are never overwritten.

The PostgreSQL invalidation triggers lock affected review rows and clear public
pointers when no valid purchase remains; valid alternative evidence is recorded
in append-only moderation history. Approval and restoration recheck eligibility.
No refunds, payment attempts or inventory are modified by review workflows.

Expanded tests exercise invalid payment states, amount/currency mismatch,
incomplete reservation consumption, ownership, CSRF, immutable evidence/content,
invalid publication pointers, alternative purchases, archived product withdrawal,
multiple purchased variations, and rollback of submission, approval and withdrawal.

Query measurements (isolated PostgreSQL, sizes 1/5/10/20 additional records):

| Dataset size | Prepared product cards | Public review context | Complete customer history (both sections) | Admin queryset and status |
| --- | --- | --- | --- | --- |
| 1 | 6 | 7 | 16 | 2 |
| 5 | 6 | 7 | 13 | 2 |
| 10 | 6 | 7 | 13 | 2 |
| 20 | 6 | 7 | 13 | 2 |

History includes framework overhead and both paginated sections; admin measures
the queryset and status rendering, not the full admin HTTP response. These are
query counts, not latency or database execution-plan benchmarks.

Browser inventory: lifecycle, no-JavaScript submission with historical delivery
and variation, guest visibility, and account history pagination/responsive widths.
The existing lifecycle covers responsive product review layout. Managed Chrome
execution was previously blocked; do not retry solely to reproduce that failure.
Owner must execute the four selected cases and verify approved historical variant
display, actual delivery date, repeated-purchase deduplication, and both history
sections at mobile and desktop widths.

Read-only original development migration plan inspected: only reviews.0001 through
0005 pending, no existing table data rewrite planned. Triggers attach to existing
orders and reservations; migration requires the normal controlled backup, restore
rehearsal and explicit owner authorization. No migration was applied.

Final actual execution:
- Full isolated PostgreSQL backend regression: 330 passed in 22.40 seconds.
- Focused review suite: 33 passed in 3.29 seconds.
- PostgreSQL concurrency: 3 passed, 30 deselected in 0.93 seconds.
- Query scaling: 1 passed, 32 deselected in 1.59 seconds.
- All focused selections overlap the full regression; no double-counting.
- During resumed work, a 329-test full regression passed before the final
  additional multi-variant test and alternative-evidence audit correction;
  final regression was rerun because source and tests changed.
- Earlier interruption: expanded review tests had 30 pass / one fail because
  CSRF middleware rejected PUT before the view's 405; corrected by using the
  ordinary authenticated test client for the method restriction assertion.
- Django check zero issues; migration consistency clean; Ruff lint and format
  clean (140 files); Tailwind build passed; Git whitespace clean.
- Browser collection: 52 total; 4 Phase 8 cases selected, 48 deselected.
- HEAD 497d33e, main; 17 tracked modifications and 22 new files, 39 candidates.
- Browser assertions remain unexecuted in the managed environment. Owner
  acceptance and original database migration still require separate control.

## Step 105.1 — Payment defaults and simulated review isolation

Owner reports all five previous review migrations applied and four browser cases
passed. Read-only development inspection found five verified mock orders: all
paid, all pending fulfillment; zero qualifying items. Mock eligibility already
worked after delivery; the missing prerequisite was fulfillment, not payment
provider rejection. No existing records changed.

Development defaults to mock and external network off; dotenv does not overwrite
explicit process environment values. Local .env contains neither payment-mode
nor network-enable key at inspection. The example makes mock an optional override.
Testing retains its deterministic base payment mode and explicit fixture overrides.
Production remains disabled and cannot accept simulated review evidence.
Application queries require mock/test or zarinpal/sandbox pairs, with
PAYMENT_ALLOW_MOCK true. PostgreSQL connection settings enable simulated review
eligibility only in development/testing; new reviews.0006_test_payment_isolation
replaces the existing trigger function to apply equivalent provider/environment
and connection policy, defaulting off when the parameter is absent. No applied
migration was edited. Migration 0006 was exercised only in isolated tests and
requires separate authorization before applying to the original database.

For local acceptance use plain runserver (prefer uv run --locked python manage.py
runserver for reproducibility). After a verified mock payment use the administrator
actions confirmation, preparation, shipment (tracking required), and delivery;
then open the customer review history. No fulfillment transitions were bypassed.
Focused browser command remains:
uv run --locked pytest -q tests/browser --browser chromium --browser-channel chrome --tb=short -k phase8_review

Actual focused Step 105.1 results: 80 passed in 5.07 seconds (payment defaults,
reviews, payments, transport). Initial run identified an empty-query alias error
in the production isolation branch; corrected and rerun successfully. Django
check passed; migration consistency clean; Ruff lint and format (141 files)
passed; Git whitespace clean. Read-only original database migration plan shows
only reviews.0006 pending; actual default settings print mock / False.
Git candidate inventory: 44 (20 modified tracked, 24 untracked), HEAD 497d33e,
branch main, staging empty. No local .env or original records modified.


## Step 105.2 — Verified-payment-based review eligibility

Owner-approved permanent replacement of the earlier delivery-based rule. A paid
order with verified matching IRT payment, permitted provider/environment and all
reservations consumed qualifies during pending, confirmed, processing, shipped or
delivered fulfillment. Cancelled and expired fulfillment, refunded payments and
unverified/reconciliation payment attempts remain excluded. Production continues
to reject simulated evidence. Awaiting-review cards display the verified payment
timestamp in Jalali format, with a delivery date only when historically recorded.
Original evidence, revisions, moderation, ownership and invalidation behavior
remain protected. Pending migration 0006 incorporates the new policy; migrations
0001–0005 remain unchanged. Startup remains uv run python manage.py runserver.

Actual Step 105.2 verification: full isolated PostgreSQL 347 passed in 22.30s;
focused reviews 46 passed in 4.12s; concurrency 3 passed in 0.94s; query scaling
1 passed in 1.72s (same counts as Step 103.1). Overlapping selections are not
additional unique tests. Django checks, migration consistency, Ruff lint and
format (141 files), Tailwind build and Git whitespace passed. Browser collection
4 of 52, 48 deselected; lifecycle no longer changes fulfillment to delivered.
Browser run remains owner-local due to the known managed Chrome restriction.
Read-only migration plan confirms 0006 alone pending; its forward SQL now uses
the permitted fulfillment set and verified payment date ordering. Reverse SQL
restores 0005 exactly. No original database changes. Do not exercise publication
and subsequent fulfillment/refund transitions in the original database until
0006 is separately authorized and applied, since the existing 0005 trigger still
uses the old delivery-based predicate. Final Git candidates 44 (20 modified,
24 untracked); main, HEAD 497d33e, staging empty.


## Step 106 — Final closure evidence (2026-12-07)

### Owner acceptance (owner-reported Step 105.5)

| Group | Passed |
| --- | ---: |
| Payment and review eligibility | 7/7 |
| Review submission | 6/6 |
| Administration | 5/5 |
| Editing and withdrawal | 6/6 |
| Storefront and account | 7/7 |
| UI and UX | 7/7 |
| Total | 38/38 |

Outstanding owner feedback: none. Functionality and visual design accepted.

### Final automated evidence (not rerun in documentation-only Step 106)

| Selection | Result | Time |
| --- | --- | --- |
| Full isolated PostgreSQL | 347 passed | 22.30s |
| Focused review | 46 passed | 4.12s |
| PostgreSQL concurrency | 3 passed | 0.94s |
| Query scaling | 1 passed | 1.72s |
| Final owner-local browser (owner-reported) | 4 passed, 48 deselected | 8.94s |

Focused backend selections overlap the full regression; do not add them to
the unique count. Earlier results are historical intermediate results. Django
checks zero issues, migration consistency no changes, Ruff lint passed, Ruff
format 141 files verified, Tailwind production build passed, Git whitespace
passed. Step 106 repeats only read-only Git checks.

### Final mandatory review policy

Payment verification and inventory finalization permanently replace delivery as
the eligibility prerequisite. The customer must own the paid order, the historical
product ID must match its variant product, the verified attempt amount must equal
the order total in IRT, and all reservations must be consumed. Permitted fulfillment
statuses: pending, confirmed, processing, shipped, delivered. Cancelled or expired
orders, failed/cancelled/uncertain/reconciliation attempts and refunded purchases
do not qualify. Another valid purchase may preserve eligibility. Mock/test and
Zarinpal/sandbox evidence are allowed only in development/testing; production
rejects simulated evidence and external network remains disabled by default.

One review per customer-product; rating 1–5 required, title/body optional.
Administrator approval and replies; pending replacement retains previous public
revision, rejection preserves it, reapproval replaces it atomically. Withdrawal
removes public contribution and retains history; resubmission uses the same
identity. Loss of last qualifying purchase clears publication and records durable
invalidation; later purchases require fresh moderation. Immutable original
evidence and append-only additional evidence/moderation history remain protected.
Awaiting cards select latest verified payment date with deterministic IDs;
optional actual delivery event only when available. Historical variation comes
from immutable snapshots. Public reviewer name is first name and surname initial;
private contact, order and payment details are not exposed. Public rating counts,
averages and distribution derive solely from published approved eligible revisions.
Measured SQL counts at 1/5/10/20 records: cards 6/6/6/6; public context 7/7/7/7;
complete history 16/13/13/13; admin queryset/status 2/2/2/2. These are query-count
checks, not exhaustive latency, execution-plan or full admin HTTP benchmarks.

### Original database migration and preservation (owner-reported)

All six reviews migrations applied:
0001_initial, 0002_history_guard, 0003_reviewmoderationhistory_evidence,
0004_alter_reviewmoderationhistory_actor, 0005_eligibility_invalidation,
0006_test_payment_isolation. Public tables 46; applied migrations 42;
pending migrations zero; PostgreSQL review protection triggers present;
pre/post migration fingerprints identical; Django checks zero issues;
migration consistency no changes.

Protected backup and restoration rehearsal records (paths are references only):

| Rehearsal | Protected backup directory | Isolated restoration database |
| --- | --- | --- |
| Initial Phase 8 | /Users/saman/GreenJewelry-Backups/phase8-20261206-233152-db0ziv | gj_phase8_restore_20261206_233416_2272 |
| Final 0006 | /Users/saman/GreenJewelry-Backups/phase8-0006-20261207-004701-b4wM1l | gj_phase8_0006_restore_20261207_004701_2272 |

Owner reports both backup integrity checks and isolated restoration rehearsals
passed. Fingerprint equality establishes preservation only for the records and
fields included in the selected pre/post fingerprint checks, not bitwise database
equality, every row/field, or exhaustive media/restore comparisons. No exhaustive
comparison is claimed. Private backup contents are outside the repository.
No migration, restore, original DB write, or media operation was performed in Step 106.

### Normal development and remaining limitations

Use original development database/media, development settings and port 8000.
Start with `uv run python manage.py runserver`, or locked alternative
`uv run --locked python manage.py runserver`. Defaults: PAYMENT_MODE=mock,
ZARINPAL_NETWORK_ENABLED=False. Explicit environment overrides retain precedence
over dotenv and defaults; no command-line payment variables needed.

Genuine external Zarinpal sandbox transactions remain unverified; external
payment activation disabled and production prohibited. Provider minimum-amount
documentation discrepancy (1000 vs 10000 Rial) and conservative code 101
handling remain as in Phase 7; ambiguous outcomes require reconciliation rather
than automatic retries/refunds. Phase 9 deferred physical native-select keyboard
checks (previously 0/25), actual screen-reader checks, comprehensive manual
no-JavaScript, accessibility/performance audit remain separately controlled;
automated browser no-JS coverage is not exhaustive manual verification.
These are retained limitations, not unresolved Phase 8 implementation failures.

Implementation, database migration, automated verification and manual/visual
acceptance complete. Git checkpoint pending owner execution. Phase 9 awaits
separate authorization.

### Step 106 read-only Git checkpoint

Verified main at 497d33e, 20 modified tracked and 24 new untracked files, 44 candidates, empty staging area and no deletions. Git whitespace passed; untracked files checked for trailing whitespace. Candidate path screening found no local .env, dumps, media, backups, caches or unrelated generated artifacts; common secret signature screening found no matches (not an exhaustive credential audit). The .env.example is the intended template. Proposed commit: Implement verified-purchase reviews and ratings through Phase 8.

Modified tracked:
- `.env.example`
- `README.md`
- `apps/catalog/views.py`
- `apps/orders/views.py`
- `config/settings/base.py`
- `config/settings/development.py`
- `config/settings/testing.py`
- `config/urls.py`
- `docs/architecture.md`
- `docs/database-design.md`
- `docs/decisions.md`
- `docs/development-roadmap.md`
- `docs/progress.md`
- `docs/requirements.md`
- `templates/accounts/account_layout.html`
- `templates/base.html`
- `templates/catalog/detail.html`
- `templates/components/product_card.html`
- `templates/orders/detail.html`
- `tests/browser/test_controlled.py`

New untracked:
- `apps/reviews/__init__.py`
- `apps/reviews/admin.py`
- `apps/reviews/apps.py`
- `apps/reviews/forms.py`
- `apps/reviews/migrations/0001_initial.py`
- `apps/reviews/migrations/0002_history_guard.py`
- `apps/reviews/migrations/0003_reviewmoderationhistory_evidence.py`
- `apps/reviews/migrations/0004_alter_reviewmoderationhistory_actor.py`
- `apps/reviews/migrations/0005_eligibility_invalidation.py`
- `apps/reviews/migrations/0006_test_payment_isolation.py`
- `apps/reviews/migrations/__init__.py`
- `apps/reviews/models.py`
- `apps/reviews/services.py`
- `apps/reviews/urls.py`
- `apps/reviews/views.py`
- `docs/phase-8-verification.md`
- `static/storefront/reviews.css`
- `templates/reviews/admin.html`
- `templates/reviews/form.html`
- `templates/reviews/history.html`
- `templates/reviews/public.html`
- `templates/reviews/withdraw.html`
- `tests/test_payment_defaults.py`
- `tests/test_reviews.py`
