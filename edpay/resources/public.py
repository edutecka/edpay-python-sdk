from typing import Any, Dict, Literal, Optional, TypedDict
from urllib.parse import quote
from edpay.wallet_types import (
    EDPayWalletChallengeCancellationResponse,
    EDPayWalletChallengeCodeConfirmationResponse,
    EDPayWalletChallengeResendResponse,
)


class EDPayPaymentMethodPricing(TypedDict, total=False):
    """Provider tariff; monetary fields are null while pricing is unavailable."""
    available: bool
    percentage_bps: Optional[int]
    fixed_fee_minor: Optional[int]
    currency_code: Optional[str]


class EDPayPaymentMethod(TypedDict, total=False):
    """Public catalog entry. Unknown future fields remain forward-compatible."""
    code: str
    name: str
    enabled: bool
    availability: str
    logo_asset: str
    logo_url: str
    pricing: EDPayPaymentMethodPricing
    channel_type: Optional[str]
    supported_currencies: Optional[list[str]]
    supported_countries: Optional[list[str]]
    supported_wallets: Optional[list[str]]
    currency_conversion: object
    required_fields: Optional[list[str]]
    extra_fields: object
    example_payload: object


class EDPayPaymentMethodsData(TypedDict, total=False):
    payment_methods: list[EDPayPaymentMethod]


class EDPayPaymentMethodsEnvelope(TypedDict, total=False):
    """Public payment-method catalog response."""
    data: EDPayPaymentMethodsData
    meta: dict[str, str]


class PublicResource:
    def __init__(self, client: Any) -> None:
        self._client = client

    def list_payment_methods(self) -> EDPayPaymentMethodsEnvelope:
        return self._client.request("GET", "/v1/public/payment-methods", authenticated=False)

    def create_checkout_wallet_challenge(
        self,
        checkout_token: str,
        authorization_mode: Optional[Literal["device_approval", "email_code", "totp_code"]] = None,
        *,
        idempotency_key: str,
        account_number: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Start buyer-scoped EDPay Wallet authorization for a payment checkout."""
        mode = authorization_mode or ("totp_code" if account_number is None else "device_approval")
        self._validate_wallet_challenge(mode, account_number)
        payload: Dict[str, Any] = {"authorization_mode": mode}
        if account_number is not None:
            payload["account_number"] = account_number
        return self._client.request(
            "POST",
            f"/v1/payments/checkouts/{quote(checkout_token, safe='')}/edpay-wallet/challenge",
            json_data=payload,
            authenticated=False,
            idempotency_key=idempotency_key,
        )

    def create_invoice_wallet_challenge(
        self,
        invoice_link_id: str,
        authorization_mode: Optional[Literal["device_approval", "email_code", "totp_code"]] = None,
        *,
        idempotency_key: str,
        account_number: Optional[str] = None,
    ) -> Dict[str, Any]:
        """Start buyer-scoped EDPay Wallet authorization for an invoice link."""
        mode = authorization_mode or ("totp_code" if account_number is None else "device_approval")
        self._validate_wallet_challenge(mode, account_number)
        payload: Dict[str, Any] = {"authorization_mode": mode}
        if account_number is not None:
            payload["account_number"] = account_number
        return self._client.request(
            "POST",
            f"/v1/invoices/checkouts/{quote(invoice_link_id, safe='')}/edpay-wallet/challenge",
            json_data=payload,
            authenticated=False,
            idempotency_key=idempotency_key,
        )

    @staticmethod
    def _validate_wallet_challenge(authorization_mode: Literal["device_approval", "email_code", "totp_code"], account_number: Optional[str]) -> None:
        if authorization_mode in ("device_approval", "email_code") and account_number is None:
            raise ValueError("EDPay account confirmation requires an account number.")
        if authorization_mode == "totp_code" and account_number is not None:
            raise ValueError("QR confirmation must omit the account number.")

    def cancel_checkout_wallet_challenge(
        self, checkout_token: str, challenge_id: str, generation: int, *, idempotency_key: str
    ) -> EDPayWalletChallengeCancellationResponse:
        """Cancel a buyer-scoped wallet challenge for a hosted payment checkout."""
        return self._client.request(
            "POST",
            f"/v1/payments/checkouts/{quote(checkout_token, safe='')}/edpay-wallet/challenge/cancel",
            json_data={"challenge_id": challenge_id, "generation": generation},
            authenticated=False,
            idempotency_key=idempotency_key,
        )

    def cancel_invoice_wallet_challenge(
        self, invoice_link_id: str, challenge_id: str, generation: int, *, idempotency_key: str
    ) -> EDPayWalletChallengeCancellationResponse:
        """Cancel a buyer-scoped wallet challenge for a hosted invoice checkout."""
        return self._client.request(
            "POST",
            f"/v1/invoices/checkouts/{quote(invoice_link_id, safe='')}/edpay-wallet/challenge/cancel",
            json_data={"challenge_id": challenge_id, "generation": generation},
            authenticated=False,
            idempotency_key=idempotency_key,
        )

    def resend_checkout_wallet_challenge(
        self, checkout_token: str, challenge_id: str, generation: int
    ) -> EDPayWalletChallengeResendResponse:
        """Re-send the same active email code; the API enforces cooldown and limits."""
        return self._client.request(
            "POST",
            f"/v1/payments/checkouts/{quote(checkout_token, safe='')}/edpay-wallet/challenge/resend",
            json_data={"challenge_id": challenge_id, "generation": generation},
            authenticated=False,
        )

    def resend_invoice_wallet_challenge(
        self, invoice_link_id: str, challenge_id: str, generation: int
    ) -> EDPayWalletChallengeResendResponse:
        """Re-send the same active email code for an invoice checkout."""
        return self._client.request(
            "POST",
            f"/v1/invoices/checkouts/{quote(invoice_link_id, safe='')}/edpay-wallet/challenge/resend",
            json_data={"challenge_id": challenge_id, "generation": generation},
            authenticated=False,
        )

    def confirm_wallet_challenge_code(
        self, challenge_id: str, generation: int, confirmation_code: str, *, idempotency_key: str
    ) -> EDPayWalletChallengeCodeConfirmationResponse:
        """Submit an 8-digit panel code without partner API-key authentication."""
        return self._client.request(
            "POST",
            "/v1/payments/edpay-wallet/confirm-code",
            json_data={"challenge_id": challenge_id, "generation": generation, "confirmation_code": confirmation_code},
            authenticated=False,
            idempotency_key=idempotency_key,
        )
