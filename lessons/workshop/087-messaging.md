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

## 089 Dead-letter cutover

Bound repeated processing attempts. Change the maximum and check which delivery is quarantined.

    >>> from lab.transaction_patterns import retry_or_dead_letter
    >>> [retry_or_dead_letter(i,3) for i in range(1,4)]
    ['retry', 'retry', 'dead_letter']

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
