# Deployment gates

- Keep [demo](demo.md) separate. Use the existing [runbook](../deployment-runbook.md), [configuration](production-configuration.md) and [recovery](backup-restoration.md). For rehearsal prepare a private environment from deploy/release/environment.example, unique Compose project and loopback ports, fresh secrets and certificates. Run the preflight and migration service before application traffic. Never reuse development or demo volumes.
- Resolve package findings against vendor backports and test exact immutable image digests before promotion. Verify locked frontend and Python builds, non-root Gunicorn, Nginx socket, private PostgreSQL, separate owner and runtime roles, restricted trigger-compatible grants, static assets, media policy and no debug or simulated settings.
- Phase 7B requires provider and domain decisions, real HTTPS before HSTS, environment secrets, host validation, encrypted off-site backup, isolated restoration, rollback, monitoring, sanitized logs, alert delivery, hosted load and recovery targets. IranServer is a candidate. awim.ir and awim.shop remain proposals.
- Keep Kavenegar and Zarinpal disabled until eligible operators confirm templates, accounts, callback and settlement conditions. Separate authorization is required for live activity. See [provider gates](phase-7ae-verification.md).
- Phase 8B requires eligible merchant, verified origin, official authentication key and audience, authorized public ingress, crawler URL and image validation, provider refresh and removal evidence, commercial terms and monitoring. Confirm updated-date applicability before implementing it. See [Torob](torob-integration.md).
- Phase 9 covers real inventory, pricing, catalog, policies and launch. No earlier stage enables public selling.

### Temporary dependency security exception

- Package: Pillow 13.0.0.
- Advisory: CVE-2026-137940.
- Recorded: 2026-12-24.
- Fixed version: None reported by pip-audit.
- Downgrade rejected: Pillow 12.3.0 has 43 known vulnerabilities.
- Applicability: No affected AWIMShop execution path identified.
- CI exception: Limited to this specific advisory.
- Residual risk remains.
- Reassessment required before production deployment.
- Remove the exception when a compatible security fix becomes available.
- All other dependency security checks remain mandatory.
