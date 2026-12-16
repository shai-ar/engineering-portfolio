# Coordinating concurrent work

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 097 Futures and ordering

Collect mapped results in input order even when work is dispatched to multiple threads. Change worker count and compare.

    >>> from concurrent.futures import ThreadPoolExecutor
    >>> with ThreadPoolExecutor(2) as pool:
    ...     values = list(pool.map(abs,[-8,2,-3]))
    >>> values
    [8, 2, 3]

Ordered mapping simplifies correlation but can delay delivery behind a slow first job. A closed pool refuses further dispatch.

    >>> try:
    ...     _ = pool.submit(abs,-1)
    ... except RuntimeError:
    ...     print("rejected")
    rejected


## 098 Context-local state

Capture a context for deferred work. Changing the caller afterward must leave the captured label intact.

    >>> from contextvars import ContextVar, copy_context
    >>> label = ContextVar('label')
    >>> token = label.set('first')
    >>> snapshot = copy_context()
    >>> _ = label.set('second')
    >>> result = label.get(), snapshot.run(label.get)
    >>> label.reset(token)
    >>> result
    ('second', 'first')

A copied context decouples task labels without copying mutable values deeply. Resetting the token prevents a subsequent job inheriting the caller label.

    >>> try:
    ...     _ = label.get()
    ... except LookupError:
    ...     print("rejected")
    rejected


## 099 One-shot notification

Signal completion through an event. A late waiter should see the signal until it is cleared.

    >>> from threading import Event, Thread
    >>> done = Event()
    >>> worker = Thread(target=done.set)
    >>> worker.start()
    >>> worker.join(2)
    >>> ready = done.wait(0)
    >>> done.clear()
    >>> ready, done.wait(0)
    (True, False)

An event remembers a signal but cannot count multiple completions. A thread object is also single-use.

    >>> try:
    ...     _ = worker.start()
    ... except RuntimeError:
    ...     print("rejected")
    rejected


## 100 Async failure isolation

Gather a successful result alongside a failed task. Convert exceptions into explicit outcomes before consuming results.

    >>> import asyncio
    >>> async def job(x):
    ...     return 12//x
    >>> async def collect():
    ...     return await asyncio.gather(job(3),job(0),return_exceptions=True)
    >>> a,b = asyncio.run(collect())
    >>> a, type(b).__name__
    (4, 'ZeroDivisionError')

Collecting exceptions preserves good results but leaves error handling to the caller. A failed result cannot be aggregated as a number.

    >>> try:
    ...     _ = a+b
    ... except TypeError:
    ...     print("rejected")
    rejected


## 101 Concurrent aggregation

Protect a compound update with a lock. Vary the number of tasks and check conservation of the total.

    >>> from threading import Lock
    >>> from concurrent.futures import ThreadPoolExecutor
    >>> lock, counts = Lock(), {'jobs':0}
    >>> def add(n):
    ...     with lock:
    ...         counts['jobs'] += n
    >>> with ThreadPoolExecutor(3) as pool:
    ...     _ = list(pool.map(add,range(10)))
    >>> counts
    {'jobs': 45}

A lock protects the update but serializes the critical section. An invalid increment must leave the count intact.

    >>> try:
    ...     _ = add('bad')
    ... except TypeError:
    ...     print("rejected")
    rejected
