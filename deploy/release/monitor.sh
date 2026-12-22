#!/usr/bin/env bash
set -euo pipefail
: "${PRIVATE_ENV:?}" "${UNIQUE_PROJECT:?}" "${BACKUP_ROOT:?}" "${CERT_FILE:?}"
dc() { docker compose --env-file "$PRIVATE_ENV" -p "$UNIQUE_PROJECT" -f compose.awim.yaml "$@"; }
dc ps
dc stats --no-stream --format 'table {{.Name}}\t{{.CPUPerc}}\t{{.MemUsage}}'
dc exec -T app df -h /app/media
dc exec -T db df -h /var/lib/postgresql/data
dc exec -T app python manage.py migrate --check
dc exec -T db psql -X -v ON_ERROR_STOP=1 -U awim_runtime -d awim -c "
SELECT state,count(*) FROM payments_paymentattempt
WHERE state IN ('unknown','reconcile') OR (state='requesting' AND created_at<now()-interval '10 minutes')
GROUP BY state;"
find "$BACKUP_ROOT" -name SHA256SUMS -mtime -1 -print | grep -q . || { echo "Backup overdue"; exit 1; }
openssl x509 -in "$CERT_FILE" -checkend "${CERT_WARNING_SECONDS:-1209600}" -noout
