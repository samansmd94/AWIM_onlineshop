# AWIM private demonstration

## Quick demo with Docker Compose

From the repository root, run `docker compose -f compose.demo.yml up --build` in a private terminal. Wait for [readiness](http://127.0.0.1:8766/health/ready/) to return `{"status": "ok"}`. Open [the storefront](http://127.0.0.1:8766/) using 127.0.0.1. Follow the [sample purchase](../../README.md#try-the-demo). Use only synthetic data.

Compose builds the existing deployment image with its compiled assets and mounts the demo scripts read-only. The launcher migrates a dedicated PostgreSQL database and seeds 16 synthetic products with bundled catalog images on first use. Database, generated keys and media persist in separate project volumes. Never share these volumes with other environments. No database port is published. Only the local web port is mapped. This is a private debug server for a trusted workstation.

- Create an optional administrator with `docker compose -f compose.demo.yml exec web python manage.py createsuperuser`. Use a separate synthetic mobile number and a private password. There is no preset administrator.
- Open [operations](http://127.0.0.1:8766/admin/operations/) or [catalog readiness](http://127.0.0.1:8766/admin/catalog-discovery/). Only local diagnostics are enabled.
- Stop with Ctrl+C or `docker compose -f compose.demo.yml stop`. Restart with the original command. Do not remove the volumes.
- If startup fails, check `docker info` and `docker compose -f compose.demo.yml ps -a`. Free port 8766 before retrying. Keep the default project name and avoid overrides in your shell or a local .env file.
- If the code is missing, use the attached foreground command without `-d`. Web log storage is disabled. Request a fresh code after the resend interval. Keep the console private and never record or share codes.

## Alternative host launcher

The following instructions apply to the original slot-based launcher on port 8765 only. It uses separate resources from the quick demo.

Use a trusted single-user workstation with Docker, uv, npm, OpenSSL and Bash. From the repository root build assets with `npm ci && npm run build` on first install. Keep localhost private. This DEBUG server and its private terminal are unsuitable for any shared or hosted deployment. Do not pipe terminal output into a log or record codes. Use synthetic data only.

## Start

The prepared slot is final. Skip init for this existing slot. For a new empty workstation run `bash scripts/demo/run init final` once. The seed contains 16 products, eight departments, variant colors, box specifications, synthetic image cards, stock, discounts and Tehran shipping. Orders accumulate through checkout. For a clean reset choose a fresh lowercase alphanumeric slot such as show2, initialize it, and substitute it in every following command. No reset deletes storage. Existing slot initialization fails before database creation.

In Terminal A

```sh
bash scripts/demo/run start final
```

In Terminal B, once for this slot, create your own temporary administrator with a different synthetic mobile and a unique password set privately

```sh
bash scripts/demo/run admin final
curl -fsS http://127.0.0.1:8765/health/ready/
docker port awim-private-demo-final
```

The readiness JSON should contain status ok and PostgreSQL should be on a random 127.0.0.1 port. The launcher checks an ID and slot label, never reuses development settings and keeps random secrets and media under ~/.local/share/awim-private-demo-final. Do not share that folder. Stop the foreground server with Ctrl-C then run `bash scripts/demo/run stop final`. Restart with the start command. An occupied port is a reason to check which server is running, never to change the bind address to a public interface.

## Consolidated owner review

Use http://127.0.0.1:8765 as the base for every path. Record PASS only for the expected result, otherwise FAIL with the step and sanitized details, or NOT VERIFIED if skipped.

1. Open / in Persian and use the language switch to English. Verify RTL and LTR navigation, department links, responsive layout and return to Persian. Check a narrow screen too.
2. Browse home and search 100. Open /product/demo-100/ and select the second color. Confirm 250,000 versus 260,000 Toman and the selected SKU in cart. /product/demo-101/ should show a 25,000 discount on 250,000. /product/demo-201/ should be unavailable.
3. Add one item, inspect quantities, go to checkout. Enter a fresh synthetic 11-digit domestic mobile beginning 09. Read the one-time message in Terminal A. An incorrect entry must fail. Enter the correct current code privately within two minutes. No message goes to a handset.
4. Complete first and last names, add a synthetic Tehran province and Tehran city address with a 10-digit postal code, select it and review the 35,000 Toman shipping fee. A single discounted 101 should total 260,000 Toman including shipping.
5. Create the order and select test payment. Confirm reference, payable amount and demonstration warning. Select success. Verify paid confirmation and /orders/ history. No card data should be requested.
6. Make two new orders and use failure then cancellation. Neither should record a successful charge. Repeat a success in English.
7. In a separate browser profile sign in at /admin/. Check /admin/orders/order/, /admin/payments/paymentattempt/ and /admin/operations/. Match order references, check test provider status, successful stock deductions and exclusion from genuine sales. Existing final slot examples 1, 2, 5 and 6 verified, 3 failed, 4 cancelled.
8. Check /admin/catalog-discovery/ for Persian local diagnostics, synthetic offers and stock. Signed-out access must require login. No external endpoint should appear.
9. Review the [engineering record](predeployment.md), [security inventory](phase-8a-findings.md) and [deployment checklist](deployment-checklist.md). Confirm isolation, acknowledge open gates and flag any unresolved owner concerns. This review does not authorize deployment or waive a security requirement.

## Focused release review (supersedes the longer checklist for final acceptance)

Use two terminals in the repository. The final slot has already received the additive reference-prefix migration. For older slots first run `bash scripts/demo/run migrate SLOT` with that server stopped. Keep the final slot. Do not initialize it again. Create an administrator only if one is needed. Use synthetic data, private passwords and loopback only.

1. Development. Run `docker compose up -d --wait db`, `docker compose ps`, then `uv run --locked manage.py runserver 127.0.0.1:8000`. Expect awimshop-db-1 healthy and http://127.0.0.1:8000/ with the existing storefront. Do not edit development products.
2. In a separate terminal run `bash scripts/demo/run start final`. At http://127.0.0.1:8765/product/demo-101/ add one item, authenticate using the private terminal code, enter synthetic Tehran details, verify 260,000 Toman and complete simulated success. Expect paid confirmation and AWIM-ORD in /orders/. Existing GJ-ORD history stays unchanged.
3. Stop only the demo server with Ctrl-C. Run `AWIMSHOP_DEMO_TIMEOUT=1 bash scripts/demo/run start final`. Place a fresh order and select test payment. Expect a support message with order number and no payment or cancel action on reload. Switch language and verify the guidance. Restore ordinary mode by stopping and running `bash scripts/demo/run start final`. Restart alone must not clear uncertainty.
4. Use `bash scripts/demo/run admin final` once if needed. Open http://127.0.0.1:8765/admin/ in a separate profile. Check the paid order and one pending attempt without an authority. In /admin/operations/ open the pending order desk, confirm simulated verification, then refresh the customer detail. Expect the same attempt to be usable again while the reservation remains valid. Only the simulator can reconstruct this identifier.
5. Check http://127.0.0.1:8765/admin/catalog-discovery/ for synthetic offers and local mode. The normal store on port 8000 must remain separate.
6. Review [preservation, payment and security gates](predeployment.md). Confirm the evidence and record any concerns. Do not interpret source acceptance as permission for deployment.

Return PASS, FAIL or NOT VERIFIED for 1–6. Stop the foreground demo with Ctrl-C then `bash scripts/demo/run stop final`.
