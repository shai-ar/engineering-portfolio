# Offline agent orchestration

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 107 Role deduplication

Request one role twice. Verify the callable runs once to avoid duplicate work.

    >>> from ai_lab.hub import Hub, Task
    >>> calls = []
    >>> hub = Hub({'read':lambda task:calls.append(task.query)},{('a','books'):{'read'}})
    >>> _ = hub.run(Task('a','books','stock'),['read','read'])
    >>> calls
    ['stock']

## 108 Preflight authorization

Reject a mixed role request before launching the permitted role. Check the call log stays empty.

    >>> from ai_lab.hub import Hub, Task
    >>> calls = []
    >>> hub = Hub({'read':lambda task:calls.append(task.query)},{('a','books'):{'read'}})
    >>> try:
    ...     hub.run(Task('a','books','stock'),['read','write'])
    ... except PermissionError:
    ...     print(calls)
    []

## 109 Partial worker failure

Preserve the successful result without returning internal error details. Compare per-role statuses.

    >>> from ai_lab.hub import Hub, Task
    >>> def fail(task):
    ...     raise ValueError('synthetic internal detail')
    >>> hub = Hub({'a':fail,'b':lambda task:4},{('t','d'):{'a','b'}})
    >>> result = hub.run(Task('t','d','query'),['a','b'])
    >>> result['a'], result['b']
    ({'status': 'error'}, {'status': 'ok', 'output': 4})

## 110 Structured tool proposals

Validate the complete proposal schema before applying read permissions. An extra field causes rejection.

    >>> from lab.ai_security import authorize_tool
    >>> request = dict(tool='search',args={'query':'stock'},request_id='r')
    >>> [authorize_tool(x,{'search:read'}).allowed for x in (request,dict(request,extra=True))]
    [True, False]

## 111 Independent resource ceilings

Check input, output and invocation counts separately. Spare input capacity cannot compensate for excess tool calls.

    >>> from lab.ai_security import budget_ok
    >>> [budget_ok(*row) for row in [(4096,1024,4),(10,10,5),(10,1025,1),(True,1,1)]]
    [True, False, False, False]
