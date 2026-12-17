# P002 · Versioned events

[Lessons](../README.md) · [Event contract](../../lab/event_contract.py) · [Replay ledger](../../lab/replay.py) · [Milestones](../../MILESTONES.md) · [Crash test](../../tests/test_replay_crash.py)

## Can an upgrade change the replay identity?

A producer upgrades between delivery attempts. Compare the normalized events, then change one minor unit. Run `python -m lessons P002` from the portfolio root.

```pycon
>>> from lab.event_contract import normalize_event
>>> identity = dict(tenantId="a", eventId="e", customerId="c", currency="EUR")
>>> old = normalize_event(dict(identity, version=1, amount="1.23"), tenant="a")
>>> def upgraded(cents):
...     return normalize_event(dict(identity, version=2, amountMinor=cents), tenant="a")
>>> old == upgraded(123)
True
>>> old == upgraded(124)
False
```

Compare normalized values before deciding whether a delivery is a replay. Retain the tenant in that comparison. Equal amounts alone cannot identify an event. The crash tests below identify the point where a retry becomes safe.

A sender times out after submitting an order. Can it retry safely if the receiver has already committed the event?

## Run the experiment

From the repository root, use Python 3.11+ with SQLite. The tests create their own synthetic events and temporary databases.

```sh
python -m unittest discover -s tests -p test_event_contract.py -v
python -m unittest discover -s tests -p 'test_replay*.py' -v
```

| Scenario | Expected result |
|---|---|
| Version 1 sends `"1.23"` and version 2 sends `123` minor units | Both normalize to the same amount. |
| A process exits immediately before commit | Reopening shows no accepted event. Redelivery inserts it. |
| A process exits immediately after commit | Reopening shows one accepted event. Redelivery returns `False`. |
| The same identity carries a different amount | `ReplayConflict` preserves the original record. |

## Why the transaction boundary matters

The ledger keys each record by tenant and event ID. SQLite serializes writers with `BEGIN IMMEDIATE`, so concurrent deliveries compare against a consistent record. The test suite also races 32 deliveries and checks that one wins.

An API can validate a payload before responding. An asynchronous consumer should acknowledge delivery only after commit. A transactional outbox can coordinate later publication. External effects still need their own idempotency controls.

The caller supplies authenticated tenant context. The process-exit tests do not simulate power loss. See the [integration design](../../docs/enterprise-integration.md) for adapter alternatives and the [broker drill](../003-distributed-resilience/broker-recovery.md) for a separate recovery experiment.

[Original contract](https://github.com/shai-ar/engineering-portfolio/pull/6) · [Crash recovery integration](https://github.com/shai-ar/engineering-portfolio/pull/56) · [Acceptance evidence](https://github.com/shai-ar/engineering-portfolio/issues/2#issuecomment-7770387692)
