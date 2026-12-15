# AWIM Stage D.11 owner-local reset

The managed session verified the original PostgreSQL connection and ran the read-only audit. The original database still contains the old catalog. Docker socket access was denied. Neither `pg_dump` nor `pg_restore` was found locally. The original volume, migrations, product records, and media have received no changes.

The audit found 262 products, including 261 public, 89 purchasable, and one draft. It plans 255 deletions, including BangleShell, and seven archives. The existing active Jewelry parent is record 13 with slug `awim-demo-jewelry`. The reset reuses record 13 under `awim-jewelry`. The old URL redirects to the Jewelry department. The other eight legacy Jewelry category records are the seven original product-type categories and `Bangle`.

## Protected products in the original database

| Product | Order items | Inventory reservations | Reviews |
| --- | ---: | ---: | ---: |
| `#19 demo-necklaces-19` | 4 | 4 | 1 |
| `#20 demo-necklaces-20` | 3 | 3 | 0 |
| `#39 demo-earrings-19` | 1 | 1 | 0 |
| `#53 demo-rings-13` | 1 | 1 | 0 |
| `#99 demo-accessories-09` | 1 | 1 | 0 |
| `#100 demo-accessories-10` | 7 | 7 | 2 |
| `#102 BangleBright` | 1 | 1 | 0 |

## Verify the target and make backups

From the repository terminal, stop the development web server and any background processes that can write to the database. Leave the existing PostgreSQL container running. Use Bash for the commands below.

```bash
set -euo pipefail
umask 077
cd '/Users/saman/Desktop/Tech/Programming/Ai Coding/ProMax AI/AWIM_onlineshop'
test "$(git branch --show-current)" = feature/v2-motion-marketplace
test "$(git rev-parse --short HEAD)" = 56c6bcf
compose=(docker compose -p greenjewelry-onlineshopproject)
db_container=$("${compose[@]}" ps -q db)
test -n "$db_container"
test "$(docker inspect -f '{{index .Config.Labels "com.docker.compose.project"}}' "$db_container")" = greenjewelry-onlineshopproject
test "$(docker inspect -f '{{range .Mounts}}{{if eq .Destination "/var/lib/postgresql/data"}}{{.Name}}{{end}}{{end}}' "$db_container")" = greenjewelry-onlineshopproject_postgres_data
docker_identity=$("${compose[@]}" exec -T db sh -ec '
  test "$POSTGRES_DB" = green_jewelry
  psql -X -A -t -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" \
    -c "select current_database() || chr(58) || system_identifier from pg_control_system()"
')
django_identity=$(uv run --locked python manage.py shell --verbosity 0 --settings=config.settings.development -c '
from django.db import connection
with connection.cursor() as cursor:
    cursor.execute("select current_database() || chr(58) || system_identifier from pg_control_system()")
    print(cursor.fetchone()[0])
')
test "$docker_identity" = "$django_identity"
printf 'Verified PostgreSQL target and Compose volume.\n'

AWIM_BACKUP_DIR=$(mktemp -d "$HOME/awim-d11-backup.XXXXXXXX")
"${compose[@]}" exec -T db sh -ec 'pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$AWIM_BACKUP_DIR/catalog.dump"
test -s "$AWIM_BACKUP_DIR/catalog.dump"
"${compose[@]}" exec -T db pg_restore --list < "$AWIM_BACKUP_DIR/catalog.dump" > "$AWIM_BACKUP_DIR/catalog.toc"
"${compose[@]}" exec -T db pg_restore --file=/dev/null < "$AWIM_BACKUP_DIR/catalog.dump"
tar -czf "$AWIM_BACKUP_DIR/media.tar.gz" media
tar -tzf "$AWIM_BACKUP_DIR/media.tar.gz" > "$AWIM_BACKUP_DIR/media.toc"
printf 'Verified backup: %s\n' "$AWIM_BACKUP_DIR"

uv run --locked python manage.py migrate --plan --settings=config.settings.development
uv run --locked python manage.py reset_awim_catalog --dry-run --settings=config.settings.development | tee "$AWIM_BACKUP_DIR/reset-before.txt"
```

Review the migration plan and dry run. The observed pending migrations are catalog `0005` and `0006`, which add department categories. The expected reset is 255 deletions and seven protected archives. If identities, counts, or dependencies differ, review the difference before proceeding.

## Apply the approved reset

Continue in the same terminal with the verified backup directory still set.

```bash
test -s "$AWIM_BACKUP_DIR/catalog.dump"
test -s "$AWIM_BACKUP_DIR/catalog.toc"
test -s "$AWIM_BACKUP_DIR/media.tar.gz"
uv run --locked python manage.py migrate catalog 0006 --settings=config.settings.development
uv run --locked python manage.py reset_awim_catalog --dry-run --settings=config.settings.development | tee "$AWIM_BACKUP_DIR/reset-after-migrations.txt"
cmp "$AWIM_BACKUP_DIR/reset-before.txt" "$AWIM_BACKUP_DIR/reset-after-migrations.txt"
uv run --locked python manage.py reset_awim_catalog --confirm-reset --settings=config.settings.development | tee "$AWIM_BACKUP_DIR/reset-execution.txt"
uv run --locked python manage.py reset_awim_catalog --dry-run --settings=config.settings.development | tee "$AWIM_BACKUP_DIR/reset-final.txt"
uv run --locked python manage.py runserver 127.0.0.1:8000 --settings=config.settings.development
```

The expected result is zero public and purchasable products, seven archived products, zero drafts, and zero remaining disposable products. Check the home page, all eight department pages, `/products/`, `/search/?q=النگو`, and `/offers/` on the original development site. In an authorized staff session, check `/admin/catalog/category/` and the category field on `/admin/catalog/product/add/`. The category list and product form should show زیورآلات. Check cart, account, and order history using existing accounts and records.
