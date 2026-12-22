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
