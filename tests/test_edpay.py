import unittest
import hashlib
import hmac
import time
from edpay.webhooks import verify_webhook_signature
from edpay.exceptions import EDPayException
from edpay.resources.public import PublicResource


class TestEDPay(unittest.TestCase):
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

        resource.create_checkout_wallet_challenge(
            "a" * 64,
            "device_approval",
            idempotency_key="wallet-checkout-1",
        )
        resource.create_invoice_wallet_challenge(
            "plink_" + "b" * 32,
            "panel_code",
            idempotency_key="wallet-invoice-1",
            account_number="12345678",
        )
        resource.confirm_wallet_challenge_code(
            "wpc_123", "12345678", idempotency_key="wallet-confirm-1"
        )

        self.assertEqual(
            client.calls,
            [
                (("POST", f"/v1/payments/checkouts/{'a' * 64}/edpay-wallet/challenge"), {
                    "json_data": {"authorization_mode": "device_approval"},
                    "authenticated": False,
                    "idempotency_key": "wallet-checkout-1",
                }),
                (("POST", f"/v1/invoices/checkouts/plink_{'b' * 32}/edpay-wallet/challenge"), {
                    "json_data": {"authorization_mode": "panel_code", "account_number": "12345678"},
                    "authenticated": False,
                    "idempotency_key": "wallet-invoice-1",
                }),
                (("POST", "/v1/payments/edpay-wallet/confirm-code"), {
                    "json_data": {"challenge_id": "wpc_123", "confirmation_code": "12345678"},
                    "authenticated": False,
                    "idempotency_key": "wallet-confirm-1",
                }),
            ],
        )


if __name__ == "__main__":
    unittest.main()
