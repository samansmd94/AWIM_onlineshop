# AWIM Phase 7A deployment audit

Local engineering only. Production is not activated. Retain the earlier compose.production.yaml rehearsal for historical reproducibility. Use separate resources for further verification. No host, domain, account capability or network access is presumed.

| Priority and severity | Observed baseline | Action |
|---|---|---|
| 1 High | compose.production.yaml uses PostgreSQL bootstrap credentials for Django. Stage 3 names and localhost certificate paths are fixed. | Dedicated non-superuser database owner, unique project, explicit environment, no published DB. |
| 1 High if exposed | Proxy TLS and Unix socket are present. No restricted staging authentication or Admin login throttle. Arbitrary host HTTP redirect targets localhost. | Allowlist destinations, restrict staging including media, rate-limit staff login, sanitize forwarded headers and logs. |
| 1 High if misconfigured | config/settings/production.py enforces cookie security, HTTPS, explicit hosts and OTP digest separation. Provider gates default off. No independently guarded production-mode commercial fixtures. | Validate release profile and secrets. Keep live providers disabled and isolate simulation. |
| 2 Medium | deploy/Dockerfile uses locked npm and uv builds, hash-pinned Gunicorn, uid 10001, static generation. Build tools remain. Nginx master starts as root. No proxy health check. | Separate runtime, non-root proxy and checks. Validate actual build locally. |
| 2 Medium | config/health.py tests SELECT 1 only. Logging and recovery mostly described in deployment-runbook.md. | Check migration readiness, log safe event metadata, rehearse restore before trusting backups. |
| 2 Medium | Direct image URLs survive archival. Raster allowlist and CSP exist. | Keep catalog artwork non-confidential. Protect staging as a whole. Separate any future sensitive uploads. |
| 2 Medium | OTP limits and transaction locks in accounts/otp.py, Kavenegar transport in notifications/sms.py, simulated order events, Zarinpal adapters and signed merchant evidence exist. No live evidence. | Test isolated responses and authoritative callbacks. Preserve exactly-once payment and stock processing. |
| 3 Informational | Production hosting, certificate issuance, remote monitoring, off-site storage and recovery capacity not verified. | Separate 7B approval. No provider-specific host coupling. |

## 7A disposition

The audit above describes the original baseline. The new compose.awim.yaml package addresses local role separation, non-root deployment, staging authentication, host validation, startup, logging and recovery without changing Stage 3 Compose. See [execution](phase-7-execution.md), [performance and security](phase-7a-performance.md) and [owner review](phase-7a-acceptance.md). External provider eligibility, approved callback, hosted TLS, off-site recovery, vulnerability scanning and alert delivery remain outstanding. The owner accepted the local engineering scope.

## Proposed pre-hosting provider checkpoint

Local engineering closed with [12/12 owner checks](phase-7a-acceptance.md#final-owner-results). A subsequent checkpoint is proposed only. Confirm official Kavenegar account, template and network requirements, and establish Zarinpal sandbox availability, merchant-domain rules and permitted callback origins. After separate approval, complete officially supported non-financial sandbox checks where possible and record unresolved restrictions. Any real SMS or financial operation requires separate authorization and an eligible account holder. No public tunnel or merchant changes authorized.

## Subsequent Phase 7A-E review

The later authorization allowed [independent provider review](phase-7ae-verification.md). Local simulations passed. Unconfirmed sandbox access and callback conditions prevented external execution. Prior owner acceptance remains unchanged.
