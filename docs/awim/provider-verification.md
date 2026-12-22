# AWIM provider evidence

## Kavenegar

[Official REST reference](https://kavenegar.com/rest.html), Verify Lookup and Status. HTTPS access to api.kavenegar.com requires an API key in the path. Do not retain request URLs, tokens, response bodies or full recipients. Lookup needs an approved advanced-service template with the matching token placeholder, receptor and token. Extra template tokens are optional for other templates. AWIM sends a single numeric token with SMS delivery. Verify panel access, plan, balance and account-specific limits with the authorized operator. Provider codes include 418 insufficient credit, 424 missing or unapproved template, 426 service tier, 431 invalid token and 432 missing placeholder. No account quota confirmed.

apps/notifications/sms.py bounds response size, rejects redirects and invalid/mismatched responses and uses a socket timeout. No blind resend on ambiguous delivery. Acceptance and message identifier do not prove handset delivery. apps/accounts/otp.py uses challenge expiry (120 seconds), 60-second resend delay, mobile/network limits and five attempts per challenge. Simulated order events are separate from OTP delivery.

Live gate pending. Outbound lookup has no application callback requirement so a permanent web host is not technically necessary for that request. Account eligibility, IP restrictions and actual reachability remain unknown. Only after separate authorization may an eligible operator confirm account/template status, inject credentials privately, test one consenting recipient, compare masked timing and provider delivery status with receipt, verify expiry and reuse rejection and disable access again. Do not paste credentials or OTPs into reports.
