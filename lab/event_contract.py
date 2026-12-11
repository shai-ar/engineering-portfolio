"""Synthetic versioned order events; tenant context must be authenticated upstream."""
from dataclasses import dataclass
import re

@dataclass(frozen=True)
class Event:
    tenant: str
    event_id: str
    customer_id: str
    amount_minor: int
    currency: str

def normalize_event(payload, *, tenant):
    if not isinstance(payload, dict):
        raise ValueError('object required')
    version = payload.get('version')
    if type(version) is not int or version not in (1, 2):
        raise ValueError('unsupported version')
    identifiers = (tenant, payload.get('tenantId'), payload.get('eventId'), payload.get('customerId'))
    if not all(isinstance(v, str) and re.fullmatch(r'[A-Za-z0-9_-]{1,128}', v) for v in identifiers):
        raise ValueError('invalid identifier')
    if identifiers[0] != identifiers[1]:
        raise ValueError('tenant mismatch')
    currency = payload.get('currency')
    if currency not in ('EUR', 'USD', 'GBP'):
        raise ValueError('unsupported currency')
    if version == 1:
        raw = payload.get('amount')
        if 'amountMinor' in payload or not isinstance(raw, str) or not re.fullmatch(r'[0-9]{1,10}(\.[0-9]{1,2})?', raw):
            raise ValueError('invalid decimal amount')
        whole, _, fraction = raw.partition('.')
        minor = int(whole) * 100 + int(fraction.ljust(2, '0'))
    else:
        minor = payload.get('amountMinor')
        if 'amount' in payload or type(minor) is not int:
            raise ValueError('invalid minor amount')
    if not 0 < minor <= 999999999999:
        raise ValueError('amount out of range')
    return Event(tenant, identifiers[2], identifiers[3], minor, currency)
