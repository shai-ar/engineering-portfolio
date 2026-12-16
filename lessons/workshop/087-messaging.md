# Transactional messaging

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 087 Atomic outbox insertion

Force a payload constraint failure. Verify the transaction rolls back the associated order.

    >>> import sqlite3
    >>> from lab.transaction_patterns import Store
    >>> store = Store(':memory:')
    >>> try:
    ...     store.create('x',None)
    ... except sqlite3.IntegrityError:
    ...     print(store.db.execute('SELECT count(*) FROM orders').fetchone()[0])
    ... finally:
    ...     store.close()
    0

One database transaction avoids a dual-write gap but requires later publishing. A valid payload must commit both records together.

    >>> store = Store(':memory:')
    >>> store.create('x','ok')
    >>> print([store.db.execute(q).fetchone()[0] for q in ('SELECT count(*) FROM orders','SELECT count(*) FROM outbox')])
    [1, 1]
    >>> store.close()

## 088 Conflicting messages

Reuse a message identity with different content. Verify a later delivery of the original remains a duplicate.

    >>> from lab.transaction_patterns import Store
    >>> store = Store(':memory:')
    >>> created = store.consume('e','first')
    >>> try:
    ...     store.consume('e','changed')
    ... except ValueError as error:
    ...     print(error,created,store.consume('e','first'))
    ... finally:
    ...     store.close()
    conflicting replay True False

Keeping the original payload detects conflicting retries at the cost of storage. The next valid identity must still be consumable.

    >>> store = Store(':memory:')
    >>> print(store.consume('other','first'))
    True
    >>> store.close()

## 089 Dead-letter cutover

Bound repeated processing attempts. Change the maximum and check which delivery is quarantined.

    >>> from lab.transaction_patterns import retry_or_dead_letter
    >>> [retry_or_dead_letter(i,3) for i in range(1,4)]
    ['retry', 'retry', 'dead_letter']

A fixed attempt budget bounds load but can quarantine transient faults. Reject attempts outside the declared range.

    >>> try:
    ...     _ = retry_or_dead_letter(0,3)
    ... except ValueError:
    ...     print("rejected")
    rejected

## 090 Reverse compensation

Fail the final step and unwind only completed work. Swap the first two steps and predict the undo order.

    >>> from lab.transaction_patterns import saga
    >>> trace = []
    >>> def step(name):
    ...     return lambda: trace.append(name), lambda: trace.append('-'+name)
    >>> def fail():
    ...     raise RuntimeError('unavailable')
    >>> try:
    ...     saga([step('hold'),step('charge'),(fail,lambda: None)])
    ... except RuntimeError:
    ...     print(trace)
    ['hold', 'charge', '-charge', '-hold']

A compensation stack preserves reverse order but loses state on process failure. A successful sequence should leave its effects in place.

    >>> trace.clear()
    >>> saga([step('hold')])
    >>> print(trace)
    ['hold']

## 091 Compensation failure

An undo step can fail independently. Check that earlier cleanup still runs and that the caller learns recovery is incomplete.

    >>> from lab.transaction_patterns import saga
    >>> cleanup = []
    >>> def fail():
    ...     raise OSError()
    >>> try:
    ...     saga([(lambda: None,lambda: cleanup.append('released')),(lambda: None,fail),(fail,fail)])
    ... except RuntimeError as error:
    ...     print(error,cleanup)
    compensation incomplete ['released']

Continuing after a failed undo maximizes cleanup but leaves work for reconciliation. A successful step must never invoke its failing compensation.

    >>> saga([(lambda: cleanup.append('ok'),fail)])
    >>> print(cleanup)
    ['released', 'ok']
