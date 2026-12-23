# Phase 7A acceptance and handoff

The engineering scope is local. Phase 6 owner approval and Phase 7A.1 approval are historical. The owner accepted all 12 local checks with no requested corrections. External verification remains open. See [execution evidence](phase-7-execution.md), [configuration](production-configuration.md), [recovery](backup-restoration.md), [provider review](provider-verification.md) and [measurements](phase-7a-performance.md).

## Requirement dispositions

| Master sections | Requirement | Status | Boundary and evidence |
|---|---|---|---|
| 1–5 | Local portable implementation, authorized branch and scoped milestones | PASS | Execution record and local history from afaf371 |
| 6–9 | Record, external restrictions and preservation | PASS | Read-only PostgreSQL business projection, media and four audit hashes |
| 10 | Commercial invariants | PASS | Regression suites and connected synthetic checkout |
| 11–12 | Existing stack and gaps | PASS | phase-7.md, accepted audit |
| 13 | Multi-stage release image and assets | PASS | Locked Docker build, static CSS, uid and persisted media probes |
| 14 | WSGI server | PASS | Gunicorn sync workers, shutdown and restart rehearsal |
| 15 | Proxy and headers | PASS | Loopback TLS, allowed host, 308, static/media and invalid-host probes |
| 16 | Compose, roles and isolation | PASS | Distinct volumes, restricted runtime, no DB host mapping in release stack |
| 17 | Initialization | PASS | Empty project migrations, grants, collectstatic, staff login and controlled stop |
| 18–19 | Configuration, secrets | PASS | Required variables, preflight negatives, independent local secrets, live profile blocked |
| 20 | Local security | PASS | Security review and regression, HSTS warning retained |
| 21 | Host portability | PASS | Configurable one-host template and canonical routing plan |
| 21 | Real DNS, alias certificates and hosted HSTS | DEFERRED WITH REASON | No registered or approved host assumed |
| 22 | Restricted staging rehearsal | PASS | staging.test authentication includes callbacks and media, separate data and disabled providers |
| 23 | Media confidentiality assessment | PASS | Public-by-URL artwork limitation remains, no confidential media authorized |
| 24–26 | Verification environment, fixtures and mode separation | PASS | Guarded local-only fixtures and isolated provider tests |
| 27 | Kavenegar public documentation | PASS | Verify Lookup contract and errors reviewed |
| 27,30 | Account-specific quotas, eligibility and live SMS | BLOCKED | Authorized operator confirmation and separate permission required |
| 28–29 | OTP adapter and local failures | PASS | Simulated SMS and account tests |
| 31 | Zarinpal published SDK assessment | PASS | SDKs describe sandbox support and payment verification |
| 31 | Current account, endpoint, domain, callback and settlement conditions | NOT VERIFIED | Official gateway pages inaccessible, SDKs insufficient |
| 32–33 | Application payment verification | PASS | Simulated transport, cancellation, timeout, mismatch, recovery and replay |
| 33 | External sandbox transaction | BLOCKED | No confirmed provider-approved callback or sandbox access |
| 34 | Live payment and settlement | DEFERRED WITH REASON | Merchant approval, infrastructure and separate authorization required |
| 35–36 | Connected purchase and failure protections | PASS | Both languages in production settings, separate concurrency and failure tests |
| 37–38 | Backup, integrity, media reuse and retention | PASS | Two local snapshots, verified archive reuse and dry-run retention |
| 39–40 | Recovery and rollback | PASS | Two clean restores, configuration and compatible image rollback |
| 41 | Recovery planning | PASS | Proposed targets only, off-site service pending |
| 42–45 | Readiness, event logging, operations and monitoring | PASS | Startup migration gate, request ID, monitor and recovery scripts |
| 46 | Local production-mode functional checks | PASS | HTTPS container and in-process Django tests explicitly distinguished |
| 47 | Performance | PASS | Query counts and timing table at three sizes |
| 48 | Targeted security checks | PASS | No independent penetration test |
| 48 | Dependency and image CVE coverage | NOT VERIFIED | No confirmed local vulnerability database |
| 49–50 | Final regression and preservation | PASS | Execution record, fresh checks, unchanged baseline |
| 51–54 | Documentation, hosting specification, matrix and scoped checkpoints | PASS | Git manifests and linked documents |
| 55 | Owner checklist prepared | PASS | Below |
| 55 | Owner execution | PASS | 12 of 12 in the isolated production-mode rehearsal |
| 56–59 | Handoff and reporting | PASS | Local scope only |
| 56 | Hosted acceptance | DEFERRED WITH REASON | Provisioning and external approvals outstanding |

## Hosting decision

For a restricted staging trial shortlist a supported Linux VPS with Docker Engine and Compose v2 supporting service completion, health checks, named volumes, internal networks and --wait. PostgreSQL 17, reliable SSD, synchronized time, SSH key access, firewall, console recovery and resource scaling are required. Provisional procurement floor 2 vCPU, 2 GiB RAM and 30 GiB SSD with builds elsewhere. Prefer 4 vCPU, 4–8 GiB and 60 GiB or more for local builds, restore drills and traffic headroom. These estimates allow room above approximately 204 MiB observed across light-load services and a 155 MiB local benchmark process. Validate image, WAL, media growth, logs and snapshot requirements before purchase. No measured minimum or hosted throughput guarantee.

Confirm regional latency, TLS/DNS, reliable registry and package access, outbound HTTPS to approved provider endpoints and secure off-site backup transfer. Inbound web ports only after authorization, restricted administrative network, no public PostgreSQL. Require certificate renewal, independent encrypted backups with restore access, resource monitoring and an upgrade path. IranServer is a candidate. Budget and provider remain open.

## Owner checklist

Use only the rehearsal project described in production-configuration.md. Keep the environment file outside the repository. For the existing temporary rehearsal on the same machine, from the repository root:

~~~sh
export UNIQUE_PROJECT=awim7a357d53e
work=/private/tmp/awim-357d53e-run1
export PRIVATE_ENV="$work/env" CERT_FILE="$work/certs/cert.pem" BACKUP_ROOT="$work/backups"
dc() { docker compose --env-file "$PRIVATE_ENV" -p "$UNIQUE_PROJECT" -f compose.awim.yaml "$@"; }
dc config -q
dc up -d --wait --wait-timeout 120
dc ps
curl --cacert "$CERT_FILE" -fsS https://localhost:9443/health/ready/
dc exec -T db psql -X -v ON_ERROR_STOP=1 -U awim_runtime -d awim < deploy/release/verify.sql
bash deploy/release/monitor.sh
bash deploy/release/recovery.sh retention
~~~

1. Confirm loopback bindings and independent project name. Temporary files can expire. If missing, use a fresh isolated project following the guide. Never substitute development configuration. The short-lived rehearsal certificate intentionally triggers the 14-day warning. Renew locally before expiry. Do not ignore a browser certificate warning or install system-wide trust.
2. With a trusted local certificate, visit the HTTPS root, change language, open both fixture products and check artwork, styling and cart. Confirm Admin requires login and the dashboard is staff-only. No staff credential was left behind. Use the guide's isolated interactive administrator command only if needed.
3. Review the two synthetic orders, test payment states, movement and simulated notifications. Do not make a purchase. Review provider gates separately with the eligible operator.
4. Compare a readiness request ID with restricted app logs. Check monitoring, recovery timing, storage and retention. Use the recovery guide only with a fresh restore target. Verify that backups stay private.
5. Inspect the host template and staging restrictions and confirm portability. Stop the local project with `dc stop` when done. Do not remove volumes.

## Phase 7B entry

After separate approval choose host and budget, register domains and configure DNS, provision restricted staging and issue TLS. Set independent secrets and provider gates, confirm account and callback permissions, perform separately authorized provider checks and hosted bilingual purchase acceptance. Activate encrypted off-site recovery and alerts. Repeat restore, security, CVE and performance checks and obtain final hosted acceptance. No Torob integration until Phase 8. Real catalog and launch remain Phase 9.

## Final owner results

The owner accepted local pre-deployment engineering in the isolated rehearsal. All 12 checks passed, with zero failures, zero unverified manual checks and no requested corrections. These results cover the local environment only.

| ID | Owner check | Result |
|---|---|---|
| 01 | Service availability | PASS |
| 02 | HTTPS and storefront | PASS |
| 03 | Persian and English presentation | PASS |
| 04 | Product presentation and media | PASS |
| 05 | Administrator authentication | PASS |
| 06 | Operational dashboard | PASS |
| 07 | Successful purchase evidence | PASS |
| 08 | Pending purchase evidence | PASS |
| 09 | Environment isolation | PASS |
| 10 | Notifications and logging | PASS |
| 11 | Monitoring and backup readiness | PASS |
| 12 | Security and deployment review | PASS |

### Owner-supplied terminal evidence

Project `awim7a357d53e` ran image `awim-local:7a9`. Django/Gunicorn, PostgreSQL 17 and Nginx were healthy. Only the proxy published ports, on 127.0.0.1:9080 and 127.0.0.1:9443. PostgreSQL had no host binding. Readiness returned `{"status": "ok"}`. The owner created restricted staff access, chose the password privately, used dedicated Chrome and disabled the account after testing.

Orders 1 and 2 showed two and one simulated events respectively. The sampled logs showed sanitized request IDs, site and administration areas and HTTP 200 statuses. No password, OTP or provider credential was visible in that sample. Other logging paths were outside this observation.

| Service | Memory (MiB) | CPU |
|---|---:|---:|
| Application | 136.60 | 0.02% |
| Nginx | 13.75 | 2.08% |
| PostgreSQL | 31.56 | 3.66% |

Combined memory was 181.91 MiB. The filesystem reported 453 GB total, 13 GB used, 417 GB available and 3% utilization. The monitored state-count query returned no rows. Certificate expiration check passed. These local readings describe a single observation and establish no sustained or hosted capacity.

### Evidence boundaries and remaining requirements

All mandatory local engineering sections have dispositions in the matrix above. No unresolved mandatory local implementation defect was identified. Provider simulation passed. The owner reviewed locally simulated orders. No external transaction or delivery was demonstrated.

- **BLOCKED** — Kavenegar account and template eligibility, actual SMS delivery and OTP verification require provider confirmation and separate authorized operator approval.
- **NOT VERIFIED** — Current Zarinpal sandbox availability, localhost and callback acceptance, domain rules and merchant eligibility. External sandbox execution remains **BLOCKED** until an approved path is confirmed.
- **NOT VERIFIED** — Dependency and container vulnerability scanning. A current scan and further security assessment remain required before commercial launch.
- **DEFERRED WITH REASON** — Live payment and settlement require eligible merchant authorization and approved infrastructure. Hosted HTTPS and HSTS, encrypted off-site backup activation, monitoring and alert delivery require provisioned services. Reassess known direct-media URL exposure before any confidential uploads. Revisit broad-search optimization, hosted capacity and performance, and commercial recovery objectives with representative workloads and agreed service targets.

Local acceptance grants no production, commercial launch or public selling approval.

## Subsequent Phase 7A-E review

The later authorization allowed [independent provider review](phase-7ae-verification.md). Local simulations passed. Unconfirmed sandbox access and callback conditions prevented external execution. Prior owner acceptance remains unchanged.
