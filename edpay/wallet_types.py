"""Typed EDPay Wallet challenge shapes returned by the partner API."""

from typing import Literal, TypedDict


class EDPayWalletQrMetadata(TypedDict):
    type: Literal["edpay-wallet-payment"]
    version: Literal[1]
    challenge_id: str


class EDPayWalletChallenge(TypedDict, total=False):
    challenge_id: str
    payment_id: str
    generation: int
    authorization_mode: Literal["device_approval", "totp_code", "email_code"]
    status: str
    payment_status: str
    expires_at: str
    expires_in_seconds: int
    qr: EDPayWalletQrMetadata


class EDPayWalletPaymentData(TypedDict, total=False):
    id: str
    reference: str
    edpay_wallet: EDPayWalletChallenge


class EDPayWalletPaymentCreateResponse(TypedDict, total=False):
    data: EDPayWalletPaymentData
    meta: dict


class EDPayWalletChallengeResponse(TypedDict):
    data: EDPayWalletChallenge


class EDPayWalletChallengeCancellation(TypedDict):
    challenge_id: str
    payment_id: str
    generation: int
    status: Literal["cancelled"]


class EDPayWalletChallengeCancellationResponse(TypedDict):
    data: EDPayWalletChallengeCancellation


class EDPayWalletChallengeResendResponse(TypedDict):
    challenge_id: str
    generation: int
    sent: Literal[True]
    expires_in_seconds: int
    resend_available_in_seconds: int


class EDPayWalletChallengeCodeConfirmationResponse(TypedDict, total=False):
    challenge_id: str
    status: Literal["succeeded"]
