## 1.6.9

- Add hosted EDPay Wallet device-approval as the default for account-number challenges.
- Add buyer-scoped email-code resend helpers for payment and invoice checkout, preserving the active challenge generation.
- Document that approval happens in the authenticated EDPay account and resend cooldown/limits are enforced by the API.

## 1.6.8

- Update EDPay Wallet authorization to generation-aware email/TOTP confirmation; payment creation returns the QR challenge inline when enabled.
- Document hosted checkout wallet code and QR handling.

# Changelog

## 1.6.7

- Add public cancellation methods for EDPay Wallet challenges in hosted payment and invoice checkouts.

## 1.6.6

- Add challenge status lookup and require the current generation when confirming an EDPay Wallet email code.

## 1.6.5

- Return EDPay Wallet challenge and QR JSON inline from payment registration when the wallet is active.
- Add EDPay Wallet account/email inputs to private checkout and a challenge-cancel helper; use API-provided expiry and payment status for retry/settlement.

## 1.6.4

- Add buyer-scoped EDPay Wallet challenge and code-confirmation methods for payment and invoice checkouts.
- Keep partner credentials off public wallet authorization requests and require idempotency keys.
- No breaking API changes.

## 1.6.3

- Add backward-compatible types for the public payment-method catalog, including `logo_url` and unavailable provider pricing.
- Clarify that incoming payment webhooks report zero platform fee and gross receiver net.
- No breaking API changes.

## 1.6.2

- Align SDK documentation with the API's private-checkout wait: the provider's 60-second PIN window starts after Master dispatch; the API deadline is 80 seconds from the request, and the SDK transport default is 90 seconds.

## 1.6.1

- Remove the SDK environment selector; matching `pk_test_`/`sk_test_` or `pk_live_`/`sk_live_` keys determine the account environment.
- Keep API requests on the single EDPay API host and update package metadata to 1.6.1.
- Wait up to 80 seconds from the API request for M-Pesa/e-Mola private checkout. The provider's separate 60-second PIN window starts after Master dispatch, and dispatch latency consumes the API deadline; SDK transport defaults to 90 seconds.

## 1.6.0

- Add the unified payment parent and child checkout operations for private API, hosted checkout, and link checkout.
- Add opaque-token buyer routes and checkout history on the parent payment.
- Keep the local Laravel payment lookup separate from the remote API retrieval.

## 1.5.0

- Improve payment method handling and idempotent payment requests.

## 1.4.0

- Add partner resources for payments, customers, payment links, invoices and invoice series, FX, wallets, webhooks, and the public payment-method catalog.
- Add hosted checkout sessions, configurable contact helpers, and method presets for supported phone methods.
- Keep public payment-method catalog and token-based checkout requests unauthenticated so private keys are not sent to public routes; session creation remains authenticated.
