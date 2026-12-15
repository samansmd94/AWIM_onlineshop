# AWIM D.12.1 owner-local rollout

Run each command individually from the actual AWIM repository, using the same terminal for the entire rollout. Stop if a command fails. Pause the development server and other catalog or payment writers until the rollout is complete.

## Verify the target and backup

1. Check the original database and Compose container.

   ```sh
   docker compose -p greenjewelry-onlineshopproject ps db
   ```

   ```sh
   docker inspect -f '{{range .Mounts}}{{println .Name .Destination}}{{end}}' "$(docker compose -p greenjewelry-onlineshopproject ps -q db)"
   ```

   Confirm `greenjewelry-onlineshopproject_postgres_data` is mounted at `/var/lib/postgresql/data`.

2. Compare the database and cluster identifiers. Both outputs must match and identify `green_jewelry`.

   ```sh
   docker compose -p greenjewelry-onlineshopproject exec -T db sh -ec 'psql -XAt -v ON_ERROR_STOP=1 -U "$POSTGRES_USER" -d "$POSTGRES_DB" -c "select current_database(), system_identifier from pg_control_system()"'
   ```

   ```sh
   uv run --locked python manage.py shell --settings=config.settings.development -c 'from django.db import connection; c=connection.cursor(); c.execute("select current_database(), system_identifier from pg_control_system()"); print(*c.fetchone(), sep="|")'
   ```

3. Create and verify a fresh database and media backup.

   ```sh
   umask 077
   ```

   ```sh
   AWIM_BACKUP_DIR=$(mktemp -d "$HOME/awim-d12-1-backup.XXXXXXXX")
   ```

   ```sh
   docker compose -p greenjewelry-onlineshopproject exec -T db sh -ec 'test "$POSTGRES_DB" = green_jewelry && pg_dump -Fc -U "$POSTGRES_USER" -d "$POSTGRES_DB"' > "$AWIM_BACKUP_DIR/development.dump"
   ```

   ```sh
   docker compose -p greenjewelry-onlineshopproject exec -T db pg_restore --file=/dev/null < "$AWIM_BACKUP_DIR/development.dump"
   ```

   ```sh
   tar -czf "$AWIM_BACKUP_DIR/media.tar.gz" media
   ```

   ```sh
   tar -tzf "$AWIM_BACKUP_DIR/media.tar.gz" > "$AWIM_BACKUP_DIR/media-contents.txt"
   ```

## History migration and legacy deletion

1. Review and apply the pending order and review history migrations.

   ```sh
   uv run --locked python manage.py migrate --plan --settings=config.settings.development
   ```

   ```sh
   uv run --locked python manage.py migrate --settings=config.settings.development
   ```

2. Review exact product blockers. Run the confirmation only after reviewing the dry run.

   ```sh
   uv run --locked python manage.py reset_awim_catalog --legacy-history --dry-run --settings=config.settings.development
   ```

   ```sh
   uv run --locked python manage.py reset_awim_catalog --legacy-history --confirm-reset --settings=config.settings.development
   ```

Cart lines, wishlists and saved items are disposable shopping references. Catalog images, discounts, specification links, variations and their values are removed with their owning product. Physical media and shared attributes remain. Order item and inventory reservation records retain their immutable original identities and snapshots when their live variant links are detached. Monetary and shipping snapshots, payments, order status history, review versions and moderation events remain. Open orders, active reservations and unresolved payment attempts block detachment.

### Original read-only obligation audit

| Product | Orders requiring resolution |
| --- | --- |
| #19 demo-necklaces-19 | #9 has a ready payment attempt. #11 is paid and awaiting fulfillment. |
| #20 demo-necklaces-20 | #3 has an active reservation. #6 and #10 are paid and awaiting fulfillment. |
| #53 demo-rings-13 | #5 has an active reservation and a ready payment attempt. |
| #100 demo-accessories-10 | #1, #4 and #8 have active reservations. #8 also has an unknown payment result. #7, #15, #16 and #17 are paid and awaiting fulfillment. |
| #102 BangleBright | #7 is paid and awaiting fulfillment. |

Products #39 and #99 have only cancelled orders with released reservations and no open payment attempts. Their order lines have complete title, SKU and identity snapshots. Expect them to be eligible, subject to the migrated dry run. Resolve the other records through the normal order, reservation and payment-reconciliation workflows. Do not assign new statuses just to pass the cleanup.

## Consolidate categories independently

```sh
uv run --locked python manage.py load_awim_demo --inspect-flat-categories --settings=config.settings.development
```

```sh
uv run --locked python manage.py load_awim_demo --confirm-flat-categories --settings=config.settings.development
```

## Validate and import the provisional catalog

The dry run validates all forty products, their source declarations and images. Confirm the dry run reports forty products to create and eight canonical categories.

```sh
uv run --locked python manage.py load_awim_demo --flat-market --development-preview --replacement-manifest docs/awim/stage-d12-1-development-catalog.json --dry-run --settings=config.settings.development
```

```sh
uv run --locked python manage.py load_awim_demo --flat-market --development-preview --replacement-manifest docs/awim/stage-d12-1-development-catalog.json --confirm-replacement --settings=config.settings.development
```

## Verify the original database

```sh
uv run --locked python manage.py shell --settings=config.settings.development -c 'from django.db.models import Count; from apps.catalog.models import Category, Product; from apps.catalog.queries import public_products; print("Categories, subcategories, Jewelry ID:", Category.objects.count(), Category.objects.filter(parent__isnull=False).count(), Category.objects.get(slug="awim-jewelry").pk); print("Total, public, purchasable, archived:", Product.objects.count(), public_products().count(), public_products(available=True).count(), Product.objects.filter(status="archived").count()); print(list(public_products().order_by().values("primary_category__slug").annotate(total=Count("pk"))))'
```

Expect eight categories, no child categories, Jewelry record 13 and five browsable products per department. Expect zero purchasable products. Archive count depends on unresolved operational obligations at execution time. Check historical orders and admin cancellation after restarting development.
