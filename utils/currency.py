"""Display and conversion helpers for the supported dashboard currencies."""

import json
from datetime import date
from typing import Union
from urllib.request import urlopen


CURRENCY_SYMBOLS = {"USD": "$", "INR": "₹"}


def currency_symbol(currency: str) -> str:
    return CURRENCY_SYMBOLS.get(currency, "$")


def format_currency(amount: Union[int, float], currency: str = "USD", decimals: int = 0) -> str:
    """Format USD with western grouping and INR with Indian lakh/crore grouping."""
    symbol = currency_symbol(currency)
    number = float(amount)
    sign = "-" if number < 0 else ""
    number = abs(number)
    if currency == "INR":
        whole, _, fraction = f"{number:.{decimals}f}".partition(".")
        if len(whole) > 3:
            tail, head = whole[-3:], whole[:-3]
            groups = []
            while head:
                groups.append(head[-2:])
                head = head[:-2]
            whole = ",".join(reversed(groups)) + "," + tail
        return f"{sign}{symbol}{whole}{'.' + fraction if decimals else ''}"
    return f"{sign}{symbol}{number:,.{decimals}f}"


def usd_inr_rate() -> tuple[float, str, bool]:
    """Fetch the latest USD→INR rate, with a conservative offline fallback.

    Returns the rate, its reference date, and whether the fallback was used.
    """
    endpoint = "https://api.frankfurter.dev/v2/rates?base=USD&quotes=INR"
    try:
        with urlopen(endpoint, timeout=4) as response:  # nosec B310: fixed HTTPS endpoint
            records = json.loads(response.read().decode("utf-8"))
        record = next(item for item in records if item["quote"] == "INR")
        return float(record["rate"]), str(record["date"]), False
    except Exception:
        return 83.0, str(date.today()), True


def convert_amount(amount: Union[int, float], from_currency: str, to_currency: str, usd_to_inr: float) -> float:
    """Convert between the two supported denominations using a USD→INR rate."""
    if from_currency == to_currency:
        return float(amount)
    multiplier = usd_to_inr if from_currency == "USD" else 1 / usd_to_inr
    return round(float(amount) * multiplier, 2)
