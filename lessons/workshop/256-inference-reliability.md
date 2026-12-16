# Inference reliability

[Software essentials for AI systems](README.md#software-essentials-for-ai-systems) · [Next group](260-evaluation-decisions.md)

The router runs behind a finite context window, a request deadline and a shared cache. Use deterministic inputs to test behavior without an inference service.

## 256 Reserve space for the reply

Run `python -m lessons.workshop 256`. Keep the instructions and newest complete turns. Stop at the first turn that would break a contiguous conversation.

    >>> def history(costs, limit, instructions, reply):
    ...     remaining = limit - instructions - reply
    ...     if remaining < 0:
    ...         raise ValueError("fixed cost exceeds limit")
    ...     start = len(costs)
    ...     while start and costs[start - 1] <= remaining:
    ...         start -= 1
    ...         remaining -= costs[start]
    ...     return costs[start:]
    >>> history([2, 4, 3], 12, 3, 2)
    [4, 3]
    >>> history([1, 8], 12, 3, 2)
    []
    >>> history([], 4, 3, 2)
    Traceback (most recent call last):
    ...
    ValueError: fixed cost exceeds limit

This linear scan assumes nonnegative token costs including framing. Empty history may require a clarification. Compare the result with a policy that skips the oversized turn and keeps older context.

## 257 Scope a prediction cache

Run `python -m lessons.workshop 257`. A cached routing suggestion belongs to a tenant, a model revision and a policy revision. Make each dependency visible in a tuple.

    >>> def key(tenant, model, policy, text):
    ...     return tenant, model, policy, text
    >>> cache = {key("north", "v1", 2, "invoice"): "billing"}
    >>> cache.get(key("north", "v1", 2, "invoice"))
    'billing'
    >>> [key(*args, "invoice") in cache for args in
    ...  [("south", "v1", 2), ("north", "v2", 2), ("north", "v1", 3)]]
    [False, False, False]
    >>> key("a:b", "c", 1, "x") == key("a", "b:c", 1, "x")
    False

Structured keys avoid delimiter collisions. More dimensions reduce cache hits. This in-memory fixture stores raw synthetic text. A deployed cache also needs access controls, retention limits and keys for any additional context.

## 258 Enforce a shared deadline

Run `python -m lessons.workshop 258`. Allocate time to an inference attempt only after reserving the time needed to return a fallback. Use milliseconds from one monotonic clock.

    >>> def timeout(now, deadline, cap, fallback):
    ...     return max(0, min(cap, deadline - now - fallback))
    >>> [timeout(now, 1000, 400, 100) for now in (0, 750, 900, 1100)]
    [400, 150, 0, 0]
    >>> timeout(890, 1000, 400, 100) >= 20
    False

The second attempt inherits the original deadline. A zero budget means skip the call. A positive budget can still be shorter than the minimum useful attempt. Try adding a 20 ms minimum to the function. A timeout alone cannot cancel remote work.

## 259 Reject an incomplete stream

Run `python -m lessons.workshop 259`. A dropped connection can leave a valid-looking queue name. Require an explicit completion event before releasing the buffered answer.

    >>> def collect(events):
    ...     chunks = []
    ...     done = False
    ...     for kind, value in events:
    ...         if done:
    ...             raise ValueError("event after completion")
    ...         if kind == "text":
    ...             chunks.append(value)
    ...         elif kind == "done":
    ...             done = True
    ...         else:
    ...             raise ValueError("unexpected event")
    ...     return "".join(chunks) if done else None
    >>> parts = [("text", "bill"), ("text", "ing")]
    >>> collect(parts + [("done", "")])
    'billing'
    >>> collect(parts) is None
    True
    >>> collect([("done", ""), ("text", "support")])
    Traceback (most recent call last):
    ...
    ValueError: event after completion

Buffering trades immediate display for an explicit commit point. The caller still needs a size limit and a content validator. Try the same response split into single characters.
