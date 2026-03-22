from __future__ import annotations

from dataclasses import dataclass
from typing import Optional

from app.config import DEFAULT_EXCHANGE_RATES
from app.tools.providers.currency_provider import ExchangeRateAPIProvider


@dataclass
class CurrencyInput:
    amount: float
    from_currency: str
    to_currency: str


@dataclass
class CurrencyOutput:
    amount: float
    from_currency: str
    to_currency: str
    exchange_rate: float
    converted_amount: float
    source: str
    last_update: Optional[str] = None
    warning: Optional[str] = None
    fallback_used: bool = False


def currency_converter_tool(amount: float, from_currency: str, to_currency: str) -> CurrencyOutput:
    provider = ExchangeRateAPIProvider()
    try:
        result = provider.convert(amount, from_currency, to_currency)
    except Exception as exc:  # pragma: no cover - network error fallback
        result = None
        warning = "Currency API error: {}. Fallback exchange rate used.".format(exc)
    else:
        warning = result.warning

    if not result or not result.success:
        if from_currency.upper() == to_currency.upper():
            rate = 1.0
        else:
            rate = DEFAULT_EXCHANGE_RATES.get((from_currency.upper(), to_currency.upper()), 1.0)
        return CurrencyOutput(
            amount=amount,
            from_currency=from_currency.upper(),
            to_currency=to_currency.upper(),
            exchange_rate=rate,
            converted_amount=round(amount * rate, 2),
            source="fallback",
            warning=warning or (result.warning if result else None),
            fallback_used=True,
        )

    data = result.data
    return CurrencyOutput(
        amount=amount,
        from_currency=from_currency.upper(),
        to_currency=to_currency.upper(),
        exchange_rate=float(data["exchange_rate"]),
        converted_amount=round(float(data["converted_amount"]), 2),
        source=result.source,
        last_update=data.get("last_update"),
        warning=result.warning,
        fallback_used=result.fallback_used,
    )
