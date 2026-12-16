# Order integration and replay

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 082 Partner amount mapping

Map a single fractional digit to integer minor units. Try adding a third fractional digit and inspect the rejection.

    >>> from lab.integration import normalize
    >>> order = normalize(dict(eventId='e',customerId='c',currency='EUR',amount='1.2'))
    >>> order.amount_minor
    120

The adapter centralizes validation at the cost of a fixed two-decimal currency model. Reject excess precision before mapping.

    >>> try:
    ...     _ = normalize(dict(eventId='e',customerId='c',currency='EUR',amount='1.234'))
    ... except ValueError:
    ...     print("rejected")
    rejected


## 083 Schema evolution

Compare legacy money strings with the new integer contract. Use a different currency on one side and check equivalence again.

    >>> from lab.event_contract import normalize_event
    >>> base = dict(tenantId='a',eventId='e',customerId='c',currency='USD')
    >>> normalize_event(dict(base,version=1,amount='1.02'),tenant='a') == normalize_event(dict(base,version=2,amountMinor=102),tenant='a')
    True

Two adapters feed a single immutable event. This keeps downstream logic stable but new versions must be explicitly supported.

    >>> try:
    ...     _ = normalize_event(dict(base,version=3,amountMinor=102),tenant='a')
    ... except ValueError:
    ...     print("rejected")
    rejected


## 084 Ambiguous fields

Reject mixed representations even when their values agree. Remove the obsolete field to migrate the sender.

    >>> from lab.event_contract import normalize_event
    >>> event = dict(version=2,tenantId='a',eventId='e',customerId='c',currency='USD',amount='1',amountMinor=100)
    >>> try:
    ...     normalize_event(event,tenant='a')
    ... except ValueError as error:
    ...     print(error)
    invalid minor amount

Strict rejection removes precedence ambiguity but requires coordinated field migration. Verify the corrected sender with only minor units.

    >>> normalize_event({k:v for k,v in event.items() if k!='amount'},tenant='a').amount_minor
    100


## 085 Transport retry policy

Separate transient gateway errors from validation failures. Only replay writes with an idempotency strategy.

    >>> from lab.integration import retryable
    >>> [s for s in [400,408,409,429,500,502,503,504] if retryable(s)]
    [408, 429, 502, 503, 504]

An explicit status set avoids retrying permanent client failures. It does not account for server backoff headers.

    >>> retryable(400)
    False


## 086 Redelivery after restart

Reopen the event ledger with the same delivery. Change the tenant in both trusted context and event to test partitioning.

    >>> from pathlib import Path
    >>> from tempfile import TemporaryDirectory
    >>> from lab.replay import accept
    >>> event = dict(version=2,tenantId='a',eventId='e',customerId='c',currency='EUR',amountMinor=50)
    >>> with TemporaryDirectory() as folder:
    ...     outcomes = [accept(Path(folder)/'events.db',event,tenant='a') for _ in range(2)]
    >>> outcomes
    [True, False]

A durable uniqueness key costs a serialized write. Acknowledging after commit prevents duplicate acceptance but does not cover external side effects.

    >>> outcomes.count(True)>1
    False
