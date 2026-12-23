# AWIM provider evidence

## Kavenegar

[Official REST reference](https://kavenegar.com/rest.html), Verify Lookup and Status. HTTPS access to api.kavenegar.com requires an API key in the path. Do not retain request URLs, tokens, response bodies or full recipients. Lookup needs an approved advanced-service template with the matching token placeholder, receptor and token. Extra template tokens are optional for other templates. AWIM sends a single numeric token with SMS delivery. Verify panel access, plan, balance and account-specific limits with the authorized operator. Provider codes include 418 insufficient credit, 424 missing or unapproved template, 426 service tier, 431 invalid token and 432 missing placeholder. No account quota confirmed.

apps/notifications/sms.py bounds response size, rejects redirects and invalid/mismatched responses and uses a socket timeout. No blind resend on ambiguous delivery. Acceptance and message identifier do not prove handset delivery. apps/accounts/otp.py uses challenge expiry (120 seconds), 60-second resend delay, mobile/network limits and five attempts per challenge. Simulated order events are separate from OTP delivery.

Live gate pending. Outbound lookup has no application callback requirement so a permanent web host is not technically necessary for that request. Account eligibility, IP restrictions and actual reachability remain unknown. Only after separate authorization may an eligible operator confirm account/template status, inject credentials privately, test one consenting recipient, compare masked timing and provider delivery status with receipt, verify expiry and reuse rejection and disable access again. Do not paste credentials or OTPs into reports.

## Zarinpal

The official [Python SDK](https://github.com/ZarinPal/Zarinpal-Python-Sdk) describes sandbox and live support and illustrates IRR and a callback URL. The [Node SDK](https://github.com/ZarinPal/ZarinPal-node-SDK/blob/main/README.md) distinguishes redirect, verification and inquiry. The main payment documentation was inaccessible during review. SDK examples cannot establish availability, supported versions or acceptance of any specific callback today.

AWIM's local contract uses HTTPS v4 JSON request, verify and inquiry on fixed sandbox or payment hosts. apps/payments/transport.py gates each mode and bounds responses and timeouts. apps/payments/zarinpal.py converts integer Toman to IRR once. A browser return never proves payment. Check provider, environment, merchant binding, amount and authority. Require positive reference for code 100. Code 101 also requires explicit matching authority and amount. Ambiguity retains the obligation for reconciliation. Never repeat initiation to resolve a lost response.

Rehearse with tests/test_payments.py::test_sandbox_shared_lifecycle using injected responses only. Sandbox network verification pending. No confirmed localhost or temporary callback permission. The local stack has no public ingress or provider egress. Do not remove authentication, open a tunnel or substitute live credentials. Before authorizing a separate sandbox profile, obtain current provider confirmation of supported endpoints, merchant eligibility, callback/domain registration, HTTPS, currency limits, cancellation semantics and reconciliation. Use independent test storage and an approved endpoint. Compare masked callback, authoritative verification, history, inventory and reporting exclusion.

Live activation deferred to 7B or later. An eligible operator can confirm identity, domain ownership requirements, merchant approval, settlement account and network prerequisites before provisioning. No confirmed route to complete live verification locally. Only with separate permission and approved infrastructure may the operator validate a controlled payment, provider inquiry, exactly-once local evidence and settlement against merchant records. Never record sensitive identifiers. No real payment, refund or settlement performed.

## Follow-up under Phase 7A-E

See [official-source findings, operator criteria, Persian support drafts and unresolved gates](phase-7ae-verification.md). No external sandbox or live response was obtained. Keep the existing rehearsal isolated.
