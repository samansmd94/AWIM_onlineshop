# Local Phase 7A performance and security

One serial Django client per route, production settings behind simulated HTTPS forwarding, isolated PostgreSQL 17. The dataset and timer follow phase-6-performance.md. Checkout measures the authenticated profile step, cart is empty. Excludes HTTP transport and image downloads. Parallel independent regressions on the host add noise. One warm-up and five samples per cell. Nearest-rank p95 is the sample maximum. Measurements below show median SQL count, median milliseconds and p95 milliseconds.

| Operation | 100 | 1,000 | 10,000 |
|---|---|---|---|
| home | 3 / 5.95 / 6.93 | 3 / 4.31 / 4.53 | 3 / 6.43 / 8.93 |
| department | 10 / 25.83 / 34.8 | 10 / 32.37 / 60.69 | 10 / 51.85 / 143.36 |
| search | 9 / 55.62 / 86.98 | 9 / 119.13 / 124.75 | 9 / 623.02 / 659.29 |
| combined | 9 / 42.57 / 52.38 | 9 / 55.55 / 59.19 | 9 / 226.15 / 251.88 |
| detail | 18 / 40.12 / 47.78 | 18 / 34.75 / 39.28 | 19 / 63.49 / 88.82 |
| quick | 10 / 14.18 / 16.99 | 10 / 26.44 / 31.18 | 10 / 25.32 / 34.54 |
| cart | 9 / 10.71 / 16.62 | 9 / 14.25 / 40.63 | 9 / 15.21 / 19.48 |
| checkout | 6 / 6.44 / 8.36 | 6 / 11.93 / 14.12 | 6 / 5.93 / 11.49 |
| admin | 10 / 46.55 / 104.22 | 10 / 54.71 / 130.55 | 10 / 55.39 / 74.08 |
| edit | 31 / 60.59 / 67.6 | 29 / 58.72 / 63.99 | 29 / 52.67 / 65.91 |
| inventory | 7 / 16.92 / 17.54 | 7 / 19.04 / 24.05 | 7 / 33.22 / 36.12 |
| dashboard | 15 / 14.08 / 16.14 | 15 / 16.1 / 18.59 | 15 / 61.27 / 98.69 |
| readiness | 9 / 3.91 / 4.1 | 9 / 4.41 / 9.94 | 9 / 4.68 / 7.61 |
| csv20 | 9 / 6.85 / 7.53 | 9 / 8.87 / 12.02 | 9 / 16.4 / 22.72 |
| export100 | 5 / 24.79 / 32.74 | 5 / 21.35 / 38.18 | 5 / 28.46 / 30.34 |
| bulk20 | 453 / 212.63 / 274.34 | 453 / 235.28 / 401.9 | 453 / 203.71 / 212.13 |

Peak test-process RSS reached 162,938,880 bytes including fixture creation. Separate Compose snapshot at light load showed app 127.1 MiB / 6.57% CPU, PostgreSQL 66.65 MiB / 0.33%, proxy 9.809 MiB / 0%. No concurrency or production throughput estimate follows. Broad search matching the entire catalog was slowest at 623.02 ms median with nine queries. The earlier 545 ms run used different settings and load. Inspect plans on representative hosted hardware before selecting indexes or changing ranking. No confirmed new query explosion. Preserve effective-price, stock and locale semantics.

## Targeted security review

- Application and proxy run as 10001, read-only root, dropped capabilities, no-new-privileges. PostgreSQL has no host port in release Compose. Runtime cannot create databases, roles or schema objects. Review DML grants on future models. Docker operators are privileged.
- Invalid Host rejected, forwarding replaced, CSRF and password-based Admin retained. Local media by known URL remains accessible. Restricted staging protects media, callback and static paths. Keep confidential files out of catalog storage. Apply HSTS after verified hosted TLS. Test staged origin, CSRF rejection and cookie flags again there.
- Regression scope includes protected previews, upload and CSV validation, URL handling, OTP limits, payment binding and idempotence. Service and Django error logging avoid raw provider and request data. Inspect infrastructure logs under restricted access. Backup sets require trusted encrypted storage.
- Trivy, Grype and pip-audit unavailable. Docker Scout present without a confirmed offline vulnerability source. No private image inventory transmitted. CVE coverage unverified. Run approved image and dependency scans against a current database before hosted activation. No independent penetration testing.

Separate loopback HTTPS checks using curl --cacert and five fresh serial connections per route against two fixture products returned 200 throughout. Median / nearest-rank p95 milliseconds including TLS were root 17.12 / 54.08, readiness 7.41 / 7.84, Admin login 12.65 / 18.56 and simple detail 50.32 / 52.10. These are small-sample smoke checks.
