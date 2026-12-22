#!/usr/bin/env bash
# Run from repository root with a private environment file and an explicit project.
set -euo pipefail
umask 077
: "${PRIVATE_ENV:?}" "${UNIQUE_PROJECT:?}" "${BACKUP_ROOT:?}"
[[ "$BACKUP_ROOT" = /* && -d "$BACKUP_ROOT" ]]
root=$(cd "$BACKUP_ROOT" && pwd -P)
case "$root/" in "$PWD/"*) echo "External backup root required" >&2; exit 1;; esac
dc() { docker compose --env-file "$PRIVATE_ENV" -p "$UNIQUE_PROJECT" -f compose.awim.yaml "$@"; }
db() { dc exec -T db "$@"; }
sql() { db psql -X -Atq -v ON_ERROR_STOP=1 -U awim_owner -d awim "$@"; }
media() { dc run --no-deps --rm -T --entrypoint sh app -ec "cd media && $1"; }
inventory() {
    sql <<'SQL' | shasum -a 256
SELECT format('SELECT %L, encode(sha256(convert_to(to_jsonb(t)::text,''UTF8'')),''hex'') FROM %I t ORDER BY 2',tablename,tablename)
FROM pg_tables WHERE schemaname='public' ORDER BY tablename
\gexec
SQL
    media 'find . -type f -print0 | sort -z | xargs -0 -r sha256sum'
}
trap 'echo "Recovery operation failed. Inspect service state and retain partial files." >&2' ERR
case "${1:-}" in
backup)
    stamp=$(date -u +%Y%m%dT%H%M%SZ)
    dir="$root/$stamp.partial"
    mkdir "$dir"
    dc stop proxy app
    db pg_dump -Fc -U awim_owner -d awim --no-acl > "$dir/database.dump"
    db pg_restore -l < "$dir/database.dump" > /dev/null
    inventory > "$dir/inventory"
    # Reuse a verified, byte-identical file inventory on the same filesystem.
    # Skip the first line (database digest) and fall back to a full archive.
    previous=$(find "$root" -mindepth 1 -maxdepth 1 -type d -name '*Z' | sort | tail -1)
    if [[ -f "$previous/SHA256SUMS" ]] &&
       (cd "$previous" && shasum -a 256 -c SHA256SUMS >/dev/null) &&
       cmp -s <(tail -n +2 "$previous/inventory") <(tail -n +2 "$dir/inventory") &&
       ln "$previous/media.tar" "$dir/media.tar"; then
        echo "Reused unchanged media"
    else
        media 'tar -cf - .' > "$dir/media.tar"
    fi
    (cd "$dir" && shasum -a 256 database.dump media.tar inventory > SHA256SUMS)
    mv "$dir" "$root/$stamp"
    echo "Backup complete $stamp. Writers stopped."
    ;;
restore)
    [[ "$UNIQUE_PROJECT" =~ ^awimrestore[a-z0-9]+$ && "${2:-}" =~ ^[0-9]{8}T[0-9]{6}Z$ ]]
    dir="$root/$2"
    (cd "$dir" && shasum -a 256 -c SHA256SUMS)
    [[ -z "$(dc ps -aq)" ]]
    [[ -z "$(docker volume ls -q --filter "label=com.docker.compose.project=$UNIQUE_PROJECT")" ]]
    dc up -d --wait db
    [[ "$(sql -c "select count(*) from pg_tables where schemaname='public'")" = 0 ]]
    db pg_restore -U awim_owner -d awim --no-owner --no-acl --single-transaction < "$dir/database.dump"
    media 'test -z "$(ls -A)" && tar -xf -' < "$dir/media.tar"
    inventory > "$root/$UNIQUE_PROJECT.check"
    cmp "$dir/inventory" "$root/$UNIQUE_PROJECT.check"
    dc up -d --wait --wait-timeout 120
    dc exec -T app python manage.py migrate --check
    dc exec -T db psql -X -v ON_ERROR_STOP=1 -U awim_runtime -d awim < deploy/release/verify.sql
    echo "Restored $2 into $UNIQUE_PROJECT"
    ;;
retention)
    echo "Review only. Keep latest daily/weekly/monthly copies for ${DAILY:-14} days, ${WEEKLY:-8} weeks, ${MONTHLY:-6} months."
    uv run --locked python deploy/release/retention.py "$root"
    ;;
*) echo "Expected backup, restore TIMESTAMP or retention" >&2; exit 2;;
esac
