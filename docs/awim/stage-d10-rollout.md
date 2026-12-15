# AWIM Stage D.10 rollout and verification

## Status

Stage D.8 visual acceptance is owner-confirmed. D.10 adds the 40-product development catalog and flat jewelry layout. The complete candidate replacement ran in an isolated PostgreSQL test. The original `green_jewelry` PostgreSQL 17.12 database received read-only checks and a validated dry-run. No development data or media was changed. The managed session was denied access to the Docker socket, and no local `pg_dump` was found. Consequently no original database backup was made and the protected rollout stopped before migrations or deletion.

| Product records | Original observed before | Original observed after dry-run | Isolated replacement result |
| --- | ---: | ---: | ---: |
| Public | 261 | 261 | 40 |
| Archived | 0 | 0 | 7 |
| Draft | 1 | 1 | 1 |
| Total | 262 | 262 | 48 |
| Permanently deleted | — | 0 | 254 |
| New products created | — | 0 | 40 |

The isolated integration test used all 40 actual manifest rows and WebP files with dedicated historical fixtures. It exercised the 254/6 audited identity sets, BangleBright archival, BangleShell retention, image retention, and replay. It preserved the fixture references. The original records have not undergone the production-sized deletion transaction. The exact proposed original deletions and exceptions are in the [read-only dry-run](stage-d10-development-dry-run.txt). Its before/after original counts are unchanged.

The five new jewelry entries are assigned directly to `awim-jewelry`. On replacement, unreferenced legacy jewelry categories with known redirects are deleted. Protected categories remain inactive and are excluded from the Django Category admin list. Existing category foreign keys, order history and physical media remain intact. Legacy public jewelry URLs redirect to `/department/jewelry/`. The category panel and jewelry hero links to former product subcategories were removed. The other seven departments retain their subcategories. No new schema migration is required. Existing migrations `0005` and `0006` are pending in the original database.

## Assortment and checks

The [D.10 development manifest](stage-d10-development-catalog.json) contains 40 distinct identified supplier products with five per department. It has 22 exact-configuration Toman price observations and 18 price-pending entries. One laptop backpack was replaced with the Bange BG-3005, which has product-level buyer feedback reported by a comparison source. Demand coverage consists of 14 retailer-breadth observations, five buyer-feedback observations, and 21 supplier/listing-only entries where stronger model-level evidence was unavailable. The latter entries remain provisional. These proxies are not AWIM sales or ratings.

All 40 primary files are original 560 × 560 WebP development illustrations, displayed with `تصویر نمایشی`. There are zero verified genuine primary photos and no licensed retailer photography in the preview. Commercial readiness requires exact photography and reuse evidence for all 40, price refresh and evidence, supplier confirmation, and approval. The development package is rejected through the strict commercial validator. Records remain unavailable for sale. Price-pending records have no variant or invented price.

The full PostgreSQL non-browser regression suite passed 394 tests. Ruff lint/format, Django checks, migration consistency, JavaScript syntax, production asset build, and Git whitespace checks passed. In a separate live isolated PostgreSQL preview I visited all eight department pages and 40 detail pages, decoded all 40 primary images, confirmed five per department, and observed all 18 pending-price states and zero purchase forms. The jewelry page had no subcategory panel. The separate browser preview database was discarded after verification.

## Owner-local execution

Use the repository directory and the original Compose project. The stop-on-error block checks the database identity, creates a private PostgreSQL archive, reads it back through pg_restore, backs up media, and prints the migration plan and dry-run. Review the printed plan before running the separate execution block.

```sh
set -e
umask 077
AWIM_BACKUP_DIR=$(mktemp -d "$HOME/awim-d10-backup.XXXXXXXX")
docker compose -p greenjewelry-onlineshopproject ps db
docker compose -p greenjewelry-onlineshopproject exec -T db sh -ec '
  test "$POSTGRES_DB" = green_jewelry
  pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"
' > "$AWIM_BACKUP_DIR/catalog.dump"
test -s "$AWIM_BACKUP_DIR/catalog.dump"
docker compose -p greenjewelry-onlineshopproject exec -T db pg_restore --list < "$AWIM_BACKUP_DIR/catalog.dump" > "$AWIM_BACKUP_DIR/catalog.toc"
docker compose -p greenjewelry-onlineshopproject exec -T db pg_restore --file=/dev/null < "$AWIM_BACKUP_DIR/catalog.dump"
tar -czf "$AWIM_BACKUP_DIR/media.tar.gz" media
tar -tzf "$AWIM_BACKUP_DIR/media.tar.gz" > "$AWIM_BACKUP_DIR/media.toc"
printf 'Verified backup: %s\n' "$AWIM_BACKUP_DIR"
uv run --locked python manage.py migrate catalog 0006 --plan --settings=config.settings.development
uv run --locked python manage.py load_awim_demo --replacement-manifest docs/awim/stage-d10-development-catalog.json --development-preview --cleanup-audit docs/awim/stage-d9-cleanup-audit.txt --dry-run --settings=config.settings.development
```

With a readable backup and the same approved cleanup scope, run the following. The confirmed import rechecks the audit and applies product removal, archiving, category retirement and replacement in one transaction. Abort on any audit discrepancy.

```sh
set -e
uv run --locked python manage.py migrate catalog 0006 --settings=config.settings.development
uv run --locked python manage.py load_awim_demo --replacement-manifest docs/awim/stage-d10-development-catalog.json --development-preview --cleanup-audit docs/awim/stage-d9-cleanup-audit.txt --dry-run --settings=config.settings.development
uv run --locked python manage.py load_awim_demo --replacement-manifest docs/awim/stage-d10-development-catalog.json --development-preview --cleanup-audit docs/awim/stage-d9-cleanup-audit.txt --confirm-replacement --settings=config.settings.development
```
