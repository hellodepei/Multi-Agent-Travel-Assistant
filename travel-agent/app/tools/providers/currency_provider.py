from __future__ import annotations

from app.config import get_settings
from app.tools.providers.common import ProviderResult, build_client


class ExchangeRateAPIProvider:
    name = "exchangerate_api"

    def __init__(self) -> None:
        self.settings = get_settings()

    def convert(self, amount: float, from_currency: str, to_currency: str) -> ProviderResult:
        if not self.settings.currency_api_key:
            return ProviderResult(
                success=False,
                source=self.name,
                warning="Missing CURRENCY_API_KEY, fallback exchange rate used.",
                fallback_used=True,
                data={},
            )

        with build_client() as client:
            resp = client.get(
                "{}/{}/pair/{}/{}/{}".format(
                    self.settings.currency_base_url.rstrip("/"),
                    self.settings.currency_api_key,
                    from_currency.upper(),
                    to_currency.upper(),
                    amount,
                )
            )
            resp.raise_for_status()
            payload = resp.json()
            if payload.get("result") != "success":
                return ProviderResult(
                    success=False,
                    source=self.name,
                    warning="ExchangeRate API returned unsuccessful response, fallback exchange rate used.",
                    fallback_used=True,
                    data={},
                    raw=payload,
                )

            return ProviderResult(
                success=True,
                source=self.name,
                data={
                    "exchange_rate": payload["conversion_rate"],
                    "converted_amount": payload["conversion_result"],
                    "last_update": payload.get("time_last_update_utc"),
                },
                raw=payload,
            )
