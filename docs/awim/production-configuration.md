# AWIM isolated release rehearsal

Keep compose.production.yaml for Stage 3. Use a fresh project name and empty project-scoped volumes for every environment. Keep the environment file outside the repository in a private directory with mode 0600. Set AWIM_IMAGE to the local release tag, AWIM_HOST to localhost, AWIM_CERTS to an absolute directory containing cert.pem and key.pem readable by UID 10001, and AWIM_PORT / AWIM_HTTP to 9443 / 9080. Generate independent random values (48 random bytes each, hex) for AWIM_BOOTSTRAP, AWIM_OWNER, AWIM_RUNTIME, AWIM_SECRET and AWIM_OTP. Keep Docker access restricted since it exposes environment values. Avoid printing resolved Compose configuration.

~~~sh
docker build -f deploy/release/Dockerfile -t awim-local:7a2 .
dc() { docker compose --env-file "$PRIVATE_ENV" -p "$UNIQUE_PROJECT" -f compose.awim.yaml "$@"; }
dc config -q
dc up -d --wait --wait-timeout 90
dc exec -T app python manage.py migrate --check
dc exec -T db psql -X -v ON_ERROR_STOP=1 -U awim_runtime -d awim < deploy/release/verify.sql
curl --cacert "$LOCAL_CA" -fsS https://localhost:9443/health/ready/
~~~

The PostgreSQL 17 entrypoint initializes only empty storage. Bootstrap retains database ownership. awim_owner owns public and its migrated objects. The one-shot migrate job applies migrations, refreshes explicit grants and collects static assets before app startup. Stop writers and back up before later upgrades. Review new table grants for each release. Changing environment files alone cannot rotate existing role passwords. Never reset volumes on startup failures. Inspect job exit codes and fix the cause. No business records are imported.

Only after authorization use interactive `dc exec app python manage.py createsuperuser`. No default administrator. Use `dc stop` for controlled shutdown and retain volumes. Gunicorn receives TERM with 45 seconds before forced exit, 30 seconds graceful timeout and 30 seconds worker timeout. Two sync workers use the private socket with up to two concurrent ordinary request connections. Budget additional database connections for jobs and administration. Benchmark before tuning. Error logs go to stderr, access logs are off. Nginx runs without capabilities, terminates TLS and replaces forwarding headers. Its health check validates configuration only. Probe HTTPS separately. The internal application network has no live provider egress.

## Release boundaries

Start with deploy/release/environment.example. AWIM_PROFILE is mandatory. Local requires localhost. For restricted staging use staging, a separate non-local host, unique project, ports, credentials, TLS directory and volumes. Put an operator-managed htpasswd file in the certificate directory, readable by the proxy. Use separate basic credentials from staff login and verify file permissions before starting. Basic authentication covers media and callbacks. Do not exempt a callback without an approved routing and validation review. Provisioning staging externally remains gated. The package rejects live profiles. Real SMS, payment networking and indexing stay off. Keep the staging catalog non-selling and restrict staff changes. Use separate local verification fixtures only. Development and pytest settings remain outside this package.

Public raster artwork, including draft and archived assets, can remain reachable under known URLs on an unrestricted site. HTML preview permissions do not extend to files. Restrict all staging paths, use only non-confidential product artwork, and require separate private storage and authorized delivery before handling sensitive uploads. Admin login throttling uses the socket peer seen by Nginx (shared NAT can group users). Django retains CSRF, secure cookies and OTP controls. HSTS awaits verified hosted TLS. Limit Docker and filesystem access. Rotate secrets through an operator-managed store, coordinate database role changes with service restarts, invalidate sessions and outstanding OTPs when appropriate. Keep provider, backup and monitoring secrets separate and absent until authorized.

For a future approved host, verify ownership and A/AAAA routing, issue and renew certificates for each served name and test renewal before enabling HSTS. Candidate canonical awim.ir and aliases www.awim.ir, awim.shop and www.awim.shop require owner confirmation. Use explicit TLS alias servers returning 308 to the fixed canonical HTTPS origin plus $request_uri. Never redirect canonical HTTPS to itself or forward unrecognized Host values. Keep staging.awim.ir separate. This loopback template supports one selected host per project and rejects other hosts.

## Local commercial fixtures

Only in a new localhost rehearsal project after the readiness probe, run:

~~~sh
dc exec -T -e AWIM_FIXTURE=isolated app python manage.py shell < deploy/release/fixtures.py
~~~

Existing catalog migrations 0005 and 0006 initialize 43 categories. The fixture checks that count and awim- prefix, empty product/order/user/province tables, isolated connection, local host, media path and disabled providers. It serializes concurrent attempts. Keep every rehearsal project and backup separate from commercial reporting. Only the fixture process temporarily uses the mock gateway. The serving process retains disabled providers. Never import these records into another environment. Storage writes survive a database rollback. Use a fresh project for a pristine retry and retain failed volumes for review.

## Monitoring and operator checks

Export PRIVATE_ENV, UNIQUE_PROJECT, CERT_FILE and BACKUP_ROOT as in the recovery guide. Run `bash deploy/release/monitor.sh` from the repository root. Inspect dc ps, dc logs --since 15m app and dc logs --since 15m proxy in a restricted terminal. Do not copy raw logs to tickets. Gunicorn on startup checks migrations first. /health/live/ tests HTTP handling, /health/ready/ probes PostgreSQL. Use GET with certificate validation through the proxy. The health payload never includes connection details. Check for HTTP 200, expected JSON and no redirects. Monitor actual HTTPS separately from nginx -t. Docker health failures need intervention even with restart policies.

In 7B schedule authenticated staging checks and restricted aggregate log collection. Alert on repeated probe failures, 5xx bursts, Django errors, OTP delivery warnings, payment unknown/reconcile or stale requesting states, resource saturation, disk pressure, backups older than 24h, nonzero recovery jobs, failed restore drills and TLS expiry within 14 days. Assign primary and escalation owners and test alerts. Check host and database free space, CPU, RSS and service restarts. Confirm signed backup integrity independently of the freshness check. Request IDs are generated server-side. Application events include status, area and payment state. Admin history remains authoritative. Nginx access logs are off, error threshold critical. Restrict infrastructure diagnostics that can still contain URLs. Never log provider payloads. Real order notification delivery is unavailable. Use simulated OperationalEvent counts for local verification only.

## Fresh local setup example

For a new test project only, start at the repository root with OpenSSL supporting -addext. The private parent directory must remain accessible only to its owner. The disposable certificate is for localhost. On a Linux host give the proxy UID access to the mounted files through appropriate group permissions or ACLs. Never use these local certificate permissions for real private keys.

~~~sh
umask 077
work=$(mktemp -d)
mkdir "$work/certs" "$work/backups"
export PRIVATE_ENV="$work/env" BACKUP_ROOT="$work/backups" CERT_FILE="$work/certs/cert.pem"
export UNIQUE_PROJECT="awimlocal$(openssl rand -hex 6)"
openssl req -x509 -newkey rsa:2048 -nodes -days 2 -subj /CN=localhost \
  -addext subjectAltName=DNS:localhost -keyout "$work/certs/key.pem" -out "$CERT_FILE"
chmod 755 "$work/certs"
chmod 644 "$work/certs/"*.pem
{
  for key in SECRET OTP BOOTSTRAP OWNER RUNTIME; do
    printf 'AWIM_%s=%s\n' "$key" "$(openssl rand -hex 48)"
  done
  printf 'AWIM_PROFILE=local\nAWIM_HOST=localhost\nAWIM_IMAGE=awim-local:7a9\n'
  printf 'AWIM_CERTS=%s\nAWIM_PORT=19444\nAWIM_HTTP=19081\n' "$work/certs"
} > "$PRIVATE_ENV"
docker build -f deploy/release/Dockerfile -t awim-local:7a9 .
dc() { docker compose --env-file "$PRIVATE_ENV" -p "$UNIQUE_PROJECT" -f compose.awim.yaml "$@"; }
dc config -q
dc up -d --wait --wait-timeout 120
curl --cacert "$CERT_FILE" -fsS https://localhost:19444/health/ready/
~~~

Verify free ports first. This example uses 19444 instead of 9443. Preserve the environment file location and unique project name in private operator storage. Keep live provider variables absent. Use the fixture command once only on the fresh project. Stop with dc stop. Generated private files and volumes remain local and require separate lifecycle management.
