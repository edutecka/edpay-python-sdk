from typing import Any, Optional, TypedDict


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
