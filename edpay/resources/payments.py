from typing import Any, Dict, Literal, Optional
from urllib.parse import quote
from edpay.wallet_types import (
    EDPayWalletChallengeCancellationResponse,
    EDPayWalletChallengeResponse,
    EDPayWalletPaymentCreateResponse,
)


class PaymentsResource:
    def __init__(self, client):
        self._client = client

    def create(self, amount_minor: int, currency: str, customer_id: Optional[str] = None,
               reference: Optional[str] = None, description: Optional[str] = None,
               *, idempotency_key: str) -> EDPayWalletPaymentCreateResponse:
        """Create the payment parent. Choose a checkout mode afterwards."""
        payload: Dict[str, Any] = {"amount_minor": amount_minor, "currency": currency}
        if customer_id is not None: payload["customer_id"] = customer_id
        if reference is not None: payload["reference"] = reference
        if description is not None: payload["description"] = description
        return self._client.request("POST", "/v1/payments", json_data=payload, idempotency_key=idempotency_key)

    def private_checkout(self, payment_id: str, method: str, phone: Optional[str] = None,
                         channel: Optional[Dict[str, Any]] = None, *, account_number: Optional[str] = None,
                         authorization_mode: Optional[Literal["device_approval", "email_code", "totp_code"]] = None,
                         idempotency_key: str) -> Dict[str, Any]:
        payload: Dict[str, Any] = {"method": method}
        if method == "edpay_wallet" and account_number is not None and authorization_mode not in (None, "device_approval", "email_code"):
            raise ValueError("EDPay Wallet account-number confirmation requires device_approval or email_code.")
        if phone is not None: payload["phone"] = phone
        if channel is not None: payload["channel"] = channel
        if account_number is not None: payload["account_number"] = account_number
        if method == "edpay_wallet":
            payload["authorization_mode"] = authorization_mode or ("totp_code" if account_number is None else "device_approval")
        elif authorization_mode is not None:
            payload["authorization_mode"] = authorization_mode
        return self._client.request("POST", f"/v1/payments/{quote(payment_id, safe='')}/private-checkout", json_data=payload, idempotency_key=idempotency_key)

    def create_edpay_wallet_challenge(
        self, payment_id: str, *, idempotency_key: str,
        account_number: Optional[str] = None,
        authorization_mode: Optional[Literal["device_approval", "email_code", "totp_code"]] = None,
    ) -> EDPayWalletChallengeResponse:
        """Start device approval (default for an account), email confirmation, or QR."""
        mode = authorization_mode or ("totp_code" if account_number is None else "device_approval")
        if mode in ("device_approval", "email_code") and account_number is None:
            raise ValueError("EDPay account confirmation requires an account number.")
        if mode == "totp_code" and account_number is not None:
            raise ValueError("QR confirmation must omit the account number.")
        payload: Dict[str, Any] = {"authorization_mode": mode}
        if account_number is not None:
            payload["account_number"] = account_number
        return self._client.request(
            "POST", f"/v1/payments/{quote(payment_id, safe='')}/edpay-wallet-challenges",
            json_data=payload, idempotency_key=idempotency_key,
        )

    def cancel_edpay_wallet_challenge(self, payment_id: str, challenge_id: str, generation: int,
                                      *, idempotency_key: str) -> EDPayWalletChallengeCancellationResponse:
        """Cancel an active wallet challenge without cancelling or duplicating the payment."""
        return self._client.request("DELETE", f"/v1/payments/{quote(payment_id, safe='')}/edpay-wallet-challenges/{quote(challenge_id, safe='')}", json_data={"generation": generation}, idempotency_key=idempotency_key)

    def get_edpay_wallet_challenge(self, payment_id: str, challenge_id: str) -> EDPayWalletChallengeResponse:
        """Read challenge status and current generation after a reload or retry."""
        return self._client.request("GET", f"/v1/payments/{quote(payment_id, safe='')}/edpay-wallet-challenges/{quote(challenge_id, safe='')}")

    def public_checkout(self, payment_id: str, embed_origin: Optional[str] = None,
                        *, idempotency_key: str) -> Dict[str, Any]:
        payload = {"embed_origin": embed_origin} if embed_origin else {}
        return self._client.request("POST", f"/v1/payments/{quote(payment_id, safe='')}/public-checkout", json_data=payload, idempotency_key=idempotency_key)

    def link_checkout(self, payment_id: str, expires_at: Optional[str] = None,
                      *, idempotency_key: str) -> Dict[str, Any]:
        payload = {"expires_at": expires_at} if expires_at else {}
        return self._client.request("POST", f"/v1/payments/{quote(payment_id, safe='')}/link-checkout", json_data=payload, idempotency_key=idempotency_key)

    def list_checkouts(self, payment_id: str) -> Dict[str, Any]:
        """List checkout executions with their mode and sessions with no submission."""
        return self._client.request("GET", f"/v1/payments/{quote(payment_id, safe='')}/checkouts")

    def get_checkout(self, token: str) -> Dict[str, Any]:
        return self._client.request("GET", f"/v1/payments/checkouts/{quote(token, safe='')}", authenticated=False)

    def submit_checkout_payment(self, token: str, method: str, phone: Optional[str] = None,
                                channel: Optional[Dict[str, Any]] = None, *, idempotency_key: str) -> Dict[str, Any]:
        payload: Dict[str, Any] = {"method": method}
        if phone is not None: payload["phone"] = phone
        if channel is not None: payload["channel"] = channel
        return self._client.request("POST", f"/v1/payments/checkouts/{quote(token, safe='')}/payment", json_data=payload, idempotency_key=idempotency_key, authenticated=False)

    def retrieve_checkout_payment(self, token: str) -> Dict[str, Any]:
        return self._client.request("GET", f"/v1/payments/checkouts/{quote(token, safe='')}/payment", authenticated=False)

    def frame_policy(self, token: str) -> Dict[str, Any]:
        return self._client.request("GET", f"/v1/payments/checkouts/{quote(token, safe='')}/frame-policy", authenticated=False)

    def list(self, limit: int = 50) -> Dict[str, Any]:
        return self._client.request("GET", "/v1/payments", params={"limit": limit})

    def retrieve(self, payment_id: str) -> Dict[str, Any]:
        return self._client.request("GET", f"/v1/payments/{quote(payment_id, safe='')}")

    def events(self, payment_id: str) -> Dict[str, Any]:
        return self._client.request("GET", f"/v1/payments/{quote(payment_id, safe='')}/events")
