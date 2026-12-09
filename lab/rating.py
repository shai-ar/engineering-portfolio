"""Deterministic tiered usage rating, integer minor units, synthetic tariffs."""
from dataclasses import dataclass
@dataclass(frozen=True)
class Tier:
    limit: int
    unit_price: int

def rate(units, tiers, overflow_price):
    if type(units) is not int or units<0 or type(overflow_price) is not int or overflow_price<0:
        raise ValueError("invalid usage or price")
    previous=0
    total=0
    for tier in tiers:
        if type(tier.limit) is not int or tier.limit<=previous or type(tier.unit_price) is not int or tier.unit_price<0:
            raise ValueError("invalid tariff")
        total+=max(0,min(units,tier.limit)-previous)*tier.unit_price
        previous=tier.limit
    return total+max(0,units-previous)*overflow_price
