"""Translate untrusted model output into a bounded scheduler request."""
import json
from types import MappingProxyType

from lab.ai_security import authorize_tool
from lab.research_budget import Budget

PRICES = MappingProxyType({"index": 2, "review": 3, "review-extra": 3, "expand": 5})


def _single_query(pairs):
    if len(pairs) != 1 or pairs[0][0] != "query":
        raise ValueError("expected one query member")
    return dict(pairs)


def propose(raw: str, scopes: frozenset[str], budget: Budget) -> str:
    """Only a granted result authorizes new work. Storage errors propagate."""
    if type(raw) is not str or len(raw) > 1024:
        return "invalid"
    try:
        if len(raw.encode("utf-8")) > 1024:
            return "invalid"
        payload = json.loads(raw, object_pairs_hook=_single_query)
        query = payload.get("query") if isinstance(payload, dict) else None
        if not isinstance(query, str) or not query.strip() or len(query) > 128:
            return "invalid"
        query.encode("utf-8")  # JSON escapes can encode an unpaired surrogate.
    except (ValueError, RecursionError):
        return "invalid"

    search = {"tool": "search", "args": {"query": query}, "request_id": query}
    if type(scopes) is not frozenset or not authorize_tool(search, scopes).allowed:
        return "denied"
    if query not in PRICES:
        return "unknown"
    return budget.request(query, PRICES[query])
