import unittest
import hashlib
import hmac
import time
from edpay.webhooks import verify_webhook_signature
from edpay.exceptions import EDPayException
from edpay.resources.public import PublicResource
from edpay.resources.payments import PaymentsResource


class TestEDPay(unittest.TestCase):
    def test_private_checkout_starts_wallet_flows_and_can_cancel_with_generation(self):
        class FakeClient:
            def __init__(self):
                self.calls = []

            def request(self, *args, **kwargs):
                self.calls.append((args, kwargs))
                if args[1] == "/v1/payments":
                    return {"data": {"id": "pay_123", "edpay_wallet": {
                        "challenge_id": "wpc_123",
                        "qr": {"type": "edpay-wallet-payment", "version": 1, "challenge_id": "wpc_123"},
                        "expires_at": "2030-01-01T00:00:00Z", "expires_in_seconds": 600,
                    }}}
                return {"data": {"challenge_id": "wpc_123", "expires_at": "2030-01-01T00:00:00Z", "expires_in_seconds": 600}}

        client = FakeClient()
        payments = PaymentsResource(client)
        created = payments.create(
            50000, "MZN", reference="ORDER-10492", idempotency_key="ORDER-10492-CREATE"
        )
        self.assertEqual(created["data"]["edpay_wallet"]["qr"]["type"], "edpay-wallet-payment")
        payments.private_checkout("pay_123", "edpay_wallet", idempotency_key="wallet-qr-1")
        payments.private_checkout(
            "pay_123", "edpay_wallet", account_number="1000000045",
            idempotency_key="wallet-device-default-1"
        )
        payments.private_checkout(
            "pay_123", "edpay_wallet", account_number="12345678",
            authorization_mode="email_code", idempotency_key="wallet-account-1"
        )
        payments.private_checkout(
            "pay_123", "edpay_wallet", account_number="12345678",
            authorization_mode="email_code", idempotency_key="wallet-email-1"
        )
        payments.get_edpay_wallet_challenge("pay_123", "wpc_123")
        payments.create_edpay_wallet_challenge(
            "pay_123", account_number="1000000045", idempotency_key="wallet-create-device-1"
        )
        payments.cancel_edpay_wallet_challenge("pay_123", "wpc_123", 2, idempotency_key="wallet-cancel-1")

        self.assertEqual(client.calls, [
            (("POST", "/v1/payments"), {
                "json_data": {"amount_minor": 50000, "currency": "MZN", "reference": "ORDER-10492"},
                "idempotency_key": "ORDER-10492-CREATE",
            }),
            (("POST", "/v1/payments/pay_123/private-checkout"), {
                "json_data": {"method": "edpay_wallet", "authorization_mode": "totp_code"},
                "idempotency_key": "wallet-qr-1",
            }),
            (("POST", "/v1/payments/pay_123/private-checkout"), {
                "json_data": {"method": "edpay_wallet", "account_number": "1000000045", "authorization_mode": "device_approval"},
                "idempotency_key": "wallet-device-default-1",
            }),
            (("POST", "/v1/payments/pay_123/private-checkout"), {
                "json_data": {"method": "edpay_wallet", "account_number": "12345678", "authorization_mode": "email_code"},
                "idempotency_key": "wallet-account-1",
            }),
            (("POST", "/v1/payments/pay_123/private-checkout"), {
                "json_data": {"method": "edpay_wallet", "account_number": "12345678", "authorization_mode": "email_code"},
                "idempotency_key": "wallet-email-1",
            }),
            (("GET", "/v1/payments/pay_123/edpay-wallet-challenges/wpc_123"), {}),
            (("POST", "/v1/payments/pay_123/edpay-wallet-challenges"), {
                "json_data": {"authorization_mode": "device_approval", "account_number": "1000000045"},
                "idempotency_key": "wallet-create-device-1",
            }),
            (("DELETE", "/v1/payments/pay_123/edpay-wallet-challenges/wpc_123"), {
                "json_data": {"generation": 2}, "idempotency_key": "wallet-cancel-1",
            }),
        ])

    def test_webhook_signature_verification(self):
        payload = b'{"event":"payment.succeeded","data":{"id":"pay_123"}}'
        secret = "whsec_test_secret_key"
        timestamp = int(time.time())
        signed_payload = str(timestamp).encode("ascii") + b"." + payload
        signature = hmac.new(secret.encode(), signed_payload, hashlib.sha256).hexdigest()
        signature_header = f"t={timestamp},v1={signature}"

        self.assertTrue(verify_webhook_signature(payload, signature_header, secret))
        self.assertFalse(verify_webhook_signature(payload, "t=invalid,v1=invalid", secret))
        self.assertFalse(verify_webhook_signature(b"other", signature_header, secret))

    def test_wallet_challenge_calls_are_public_and_idempotent(self):
        class FakeClient:
            def __init__(self):
                self.calls = []

            def request(self, *args, **kwargs):
                self.calls.append((args, kwargs))
                return {"data": {"challenge_id": "wpc_123"}}

        client = FakeClient()
        resource = PublicResource(client)

        with self.assertRaises(ValueError):
            resource.create_checkout_wallet_challenge(
                "a" * 64, "email_code", idempotency_key="wallet-email-no-account"
            )
        with self.assertRaises(ValueError):
            resource.create_invoice_wallet_challenge(
                "plink_" + "b" * 32, "totp_code", idempotency_key="wallet-qr-with-account",
                account_number="12345678",
            )

        resource.create_checkout_wallet_challenge(
            "a" * 64,
            "totp_code",
            idempotency_key="wallet-checkout-1",
        )
        resource.create_invoice_wallet_challenge(
            "plink_" + "b" * 32,
            "email_code",
            idempotency_key="wallet-invoice-1",
            account_number="12345678",
        )
        resource.create_checkout_wallet_challenge(
            "c" * 64, account_number="1000000045", idempotency_key="wallet-device-approval-1"
        )
        resource.resend_checkout_wallet_challenge("a" * 64, "wpc_email", 2)
        resource.resend_invoice_wallet_challenge("plink_" + "b" * 32, "wpc_invoice_email", 3)
        resource.confirm_wallet_challenge_code(
            "wpc_123", 2, "12345678", idempotency_key="wallet-confirm-1"
        )

        self.assertEqual(
            client.calls,
            [
                (("POST", f"/v1/payments/checkouts/{'a' * 64}/edpay-wallet/challenge"), {
                    "json_data": {"authorization_mode": "totp_code"},
                    "authenticated": False,
                    "idempotency_key": "wallet-checkout-1",
                }),
                (("POST", f"/v1/invoices/checkouts/plink_{'b' * 32}/edpay-wallet/challenge"), {
                    "json_data": {"authorization_mode": "email_code", "account_number": "12345678"},
                    "authenticated": False,
                    "idempotency_key": "wallet-invoice-1",
                }),
                (("POST", f"/v1/payments/checkouts/{'c' * 64}/edpay-wallet/challenge"), {
                    "json_data": {"authorization_mode": "device_approval", "account_number": "1000000045"},
                    "authenticated": False,
                    "idempotency_key": "wallet-device-approval-1",
                }),
                (("POST", f"/v1/payments/checkouts/{'a' * 64}/edpay-wallet/challenge/resend"), {
                    "json_data": {"challenge_id": "wpc_email", "generation": 2},
                    "authenticated": False,
                }),
                (("POST", f"/v1/invoices/checkouts/plink_{'b' * 32}/edpay-wallet/challenge/resend"), {
                    "json_data": {"challenge_id": "wpc_invoice_email", "generation": 3},
                    "authenticated": False,
                }),
                (("POST", "/v1/payments/edpay-wallet/confirm-code"), {
                    "json_data": {"challenge_id": "wpc_123", "generation": 2, "confirmation_code": "12345678"},
                    "authenticated": False,
                    "idempotency_key": "wallet-confirm-1",
                }),
            ],
        )

    def test_hosted_wallet_challenge_cancellation_is_public_and_idempotent(self):
        class FakeClient:
            def __init__(self):
                self.calls = []

            def request(self, *args, **kwargs):
                self.calls.append((args, kwargs))
                return {"data": {"challenge_id": "wpc_123", "status": "cancelled"}}

        client = FakeClient()
        resource = PublicResource(client)

        resource.cancel_checkout_wallet_challenge(
            "c" * 64, "wpc_payment", 3, idempotency_key="cancel-payment-1"
        )
        resource.cancel_invoice_wallet_challenge(
            "plink_" + "d" * 32, "wpc_invoice", 2, idempotency_key="cancel-invoice-1"
        )

        self.assertEqual(
            client.calls,
            [
                (("POST", f"/v1/payments/checkouts/{'c' * 64}/edpay-wallet/challenge/cancel"), {
                    "json_data": {"challenge_id": "wpc_payment", "generation": 3},
                    "authenticated": False,
                    "idempotency_key": "cancel-payment-1",
                }),
                (("POST", f"/v1/invoices/checkouts/plink_{'d' * 32}/edpay-wallet/challenge/cancel"), {
                    "json_data": {"challenge_id": "wpc_invoice", "generation": 2},
                    "authenticated": False,
                    "idempotency_key": "cancel-invoice-1",
                }),
            ],
        )


if __name__ == "__main__":
    unittest.main()
