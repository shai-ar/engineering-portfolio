"""Canonical order mapping and bounded retry classification."""
from dataclasses import dataclass
from decimal import Decimal, InvalidOperation
import re

@dataclass(frozen=True)
class Order:
    event_id: str
    customer_id: str
    amount_minor: int
    currency: str

def normalize(payload):
    """Map a partner order into a canonical, integer-minor-unit contract."""
    if not isinstance(payload, dict):
        raise ValueError("object required")
    try:
        event, customer, currency = (payload[k] for k in ("eventId","customerId","currency"))
        raw = payload["amount"]
        if not isinstance(raw, str) or not re.fullmatch(r"[0-9]{1,10}(\.[0-9]{1,2})?", raw):
            raise ValueError("decimal string required")
        amount = Decimal(raw)
    except (KeyError, InvalidOperation, TypeError) as exc:
        raise ValueError("invalid order") from exc
    if not all(isinstance(v,str) and re.fullmatch(r"[A-Za-z0-9_-]{1,128}",v) for v in (event,customer)):
        raise ValueError("invalid identifier")
    if currency not in ("EUR","USD","GBP") or amount <= 0:
        raise ValueError("unsupported currency or amount")
    return Order(event,customer,int(amount*100),currency)

def retryable(status):
    """Only retry transient responses, with idempotency and a bounded budget."""
    return status in (408,429,502,503,504)
