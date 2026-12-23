# Phase 7A-E pre-hosting verification

Local evidence checkpoint on 2026-12-23 UTC. Phase 7A remains accepted. No authenticated provider responses, support replies or account records were available. All external links below were reviewed or attempted on that date.

## E.1–3 Kavenegar

[Official REST reference](https://kavenegar.com/rest.html), Verify Lookup, status table and general error table. The outbound HTTPS lookup path is /v1/{API-KEY}/verify/lookup.json on api.kavenegar.com. The path is sensitive. Use an approved template, matching token placeholder, receptor and token. Optional token2, token3, token10 and token20 support other template fields. SMS is the default channel. Lookup requires advanced service. AWIM uses one domestic recipient and one five-digit code. No callback or permanent server is specified for lookup. Local egress permission, identity, plan, balance, template, recipient eligibility, IP allowlist, domain requirements and actual limits must be confirmed for this account.

Provider body codes include 418 insufficient credit, 424 missing or unapproved template, 426 advanced service required, 431 invalid token and 432 missing placeholder. 416 indicates an IP mismatch, 429 an IP restriction and 451 excessive calls in a time window. Body code 501 restricts test sending to the account owner's number. That can still deliver a real message. No non-delivery simulator or universal lookup quota established. Explicit IP configuration rules for other methods do not establish a universal domestic lookup rule. Status 1 means queued, 4/5 forwarded and 10 delivered. Confirm receipt independently.

Reviewed apps/notifications/sms.py, apps/accounts/otp.py and config/settings/sms.py. Fixed host, encoded parameters, bounded reads, socket timeout, sanitized failure categories and no blind retry remain intact. Queued and forwarded states permit challenge activation without claiming delivery. A 5xx body code including 501 is conservatively ambiguous. Both rejection and ambiguity prevent successful binding. Check account status manually. Challenge lifetime 120 seconds, resend delay 60 seconds, five attempts, mobile/network limits, digest storage and closure prevent reuse. Order OperationalEvent rows are simulated and separate from OTP delivery. No confirmed material adapter incompatibility.

Authorized holder checklist before any separate live approval

- Verify account standing, advanced Lookup entitlement, balance, approved template name and single-token text privately.
- Confirm consenting recipient eligibility, test restrictions, quotas, local egress and IP/domain policy. Never supply secrets or recipient numbers in project records.
- Only after separate authorization, the eligible operator must establish provider acceptance, handset receipt, correct template, successful authentication, rejection after use and expiry, sanitized records and absence of duplicate or unintended delivery. Record masked outcomes and timings only. Keep the accepted rehearsal offline from providers.

### Draft for Kavenegar support, unsent

سلام، لطفاً بفرمایید آیا سرویس پیشرفته و Verify Lookup برای حساب ما فعال است و الگوی رمز یک‌بارمصرف با یک پارامتر token تأیید شده است؟ آیا پیش از تهیهٔ هاست و دامنه، استفاده از محیط محلی مجاز است؟ آیا به IP ثابت یا ثبت IP خروجی نیاز داریم؟ محدودیت گیرنده، سقف درخواست و فاصلهٔ ارسال چیست؟ آیا محیط آزمایشی بدون تحویل واقعی پیامک دارید؟ لطفاً مستندات جاری را معرفی کنید.

## E.4–6 Zarinpal

[Official Python SDK](https://github.com/ZarinPal/Zarinpal-Python-Sdk) shows sandbox mode, a merchant ID argument, HTTPS callback example and IRR usage. [Official gateway overview](https://www.zarinpal.com/payment-gateway) and [provider homepage](https://www.zarinpal.com/) describe merchant services. They do not establish approval or settlement for AWIM. The [documentation index](https://www.zarinpal.com/docs/) returned no readable text. The [connection guide](https://www.zarinpal.com/docs/paymentGateway/connectToGateway.html), [sandbox guide](https://www.zarinpal.com/docs/paymentGateway/sandBox.html) and [FAQ](https://www.zarinpal.com/faq.html) were inaccessible through the research tool. No inference of service outage. No merchant activation, eligibility or callback policy inferred from examples.

AWIM contract under test, pending current provider confirmation

- apps/payments/transport.py and zarinpal.py separate sandbox.zarinpal.com from payment.zarinpal.com. HTTPS POST paths /pg/v4/payment/{request,verify,inquiry}.json, redirect /pg/StartPay/{authority}. Adapter converts integer Toman to IRR once. Local sandbox range 1,000–100,000,000 Toman. Confirm active versions, endpoints, units, amount bounds and response fields with the provider.
- config/settings/payment.py requires live HTTPS, default port or 443, /payments/callback/ without query, fragment or user information. The localhost HTTP URL in tests is intercepted. No evidence that localhost, port 9443, self-signed TLS, temporary domains or restricted staging are supported externally. The proxy also requires authentication on staging callbacks. Keep that protection.
- views.py, services.py and evidence.py bind attempts to provider, environment, merchant and order. Browser status cannot authorize a sale. NOK alone retains the obligation. Verification requires a positive reference and consistent supplied amount, merchant and authority. Code 101 also requires explicit matching amount and authority. Missing proof stays unresolved for reconciliation. No confirmed provider contradiction to this conservative handling.

External test blocked before initiation. Require written confirmation of active non-financial sandbox, eligible access without live credentials, accepted local callback without public exposure or purchase, approved test identifiers and supported contract. If satisfied, use a separate isolated project with synthetic data and trusted TLS. Record request, redirect, return, authoritative verify, failure, cancellation, timeout, replay, reconciliation, one stock deduction and exclusion from commercial reports. Never reuse the accepted project, bypass TLS, open a tunnel or change merchant settings. No live credentials requested.

### Draft for Zarinpal support, unsent

سلام، آیا سندباکس رسمی زرین‌پال اکنون فعال است و پیش از تهیهٔ هاست، بدون تراکنش واقعی و بدون شناسهٔ پذیرندهٔ زنده قابل استفاده است؟ آیا پذیرندهٔ فعال لازم است؟ لطفاً نسخه و نشانی‌های API، واحد پول، بازهٔ مبلغ و شرایط تأیید پاسخ‌های ۱۰۰ و ۱۰۱ را اعلام کنید. آیا بازگشت به https://localhost:9443/payments/callback/ مجاز است؟ شرایط پورت، گواهی HTTPS، تطابق دامنه و استفاده از زیردامنهٔ موقت با دسترسی محدود چیست؟ برای فعال‌سازی واقعی چه تأییدهای هویتی و کسب‌وکار، دامنه، محل میزبانی و حساب تسویه لازم است؟ لطفاً راهنمای رسمی جاری را ارسال کنید.

## Hosting dependencies and acceptance

| Requirement | Hosting dependency | Disposition |
|---|---|---|
| OTP, failure, expiry, retry and replay tests | Possible before hosting | PASS — local simulation |
| Lookup entitlement, template, quota, IP and permitted recipients | Conditional on account approval | REQUIRES AUTHORIZED ACCOUNT HOLDER |
| Actual receipt and authentication | Conditional on account approval and separate authorization | REQUIRES AUTHORIZED ACCOUNT HOLDER |
| Non-delivery SMS simulator and universal domain rule | Not yet established | NOT VERIFIED |
| Payment request, redirect, callback, replay, failure, reconciliation, inventory and reporting | Possible before hosting | PASS — local simulation |
| Current sandbox service, credentials, contract and callback policy | Not yet established | NOT VERIFIED |
| External sandbox lifecycle | Conditional on official sandbox availability and permitted private callback | BLOCKED |
| Identity, business approval, merchant status, bank and settlement eligibility | Requires eligible merchant authorization | REQUIRES AUTHORIZED ACCOUNT HOLDER |
| Domain ownership proof if mandated | Requires a verified domain | NOT VERIFIED |
| Exact merchant-domain, local port, TLS and host-location restrictions | Not yet established | NOT VERIFIED |
| Deployed callback, hosted egress and TLS | Requires hosted infrastructure | DEFERRED TO PHASE 7B WITH REASON — no approved deployment |
| Live payment and settlement evidence | Requires eligible merchant authorization | DEFERRED TO PHASE 7B WITH REASON — separate permission and approved infrastructure pending |

No external sandbox or authorized live PASS. No confirmed requirement for permanent hosting solely to make an outbound lookup. A mandated registered callback could prevent pre-hosting payment verification. Neither awim.ir nor awim.shop is assumed owned. IranServer is a candidate only. Obtain redacted official answers before reassessment. Phase 7B requires separate approval.
