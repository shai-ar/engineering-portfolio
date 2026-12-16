# Stacks and queues

[Workshop catalog](README.md) · [Fundamentals](README.md#fundamentals)

Predict each result before running it. Change one input and explain which rule still holds.

## 242 Evaluate a postfix subtraction

Pop the right operand first. Run `python -m lessons.workshop 242`.

    >>> def solve(x):
    ...     stack = x.copy()
    ...     right = stack.pop()
    ...     return stack.pop() - right
    >>> solve([8, 3])
    5
    >>> solve([3, 8])
    -5

Reversing the order changes subtraction even though addition would hide the bug. Assume two operands.

## 243 Undo the most recent edit

Use the end of a list as a stack. Run `python -m lessons.workshop 243`.

    >>> def solve(x):
    ...     return x.pop() if x else None
    >>> solve(['a', 'b'])
    'b'
    >>> solve([]) is None
    True

The guard avoids underflow. A redo operation needs its own history.

## 244 Serve the oldest request

Remove work in arrival order. Run `python -m lessons.workshop 244`.

    >>> from collections import deque
    >>> def solve(x):
    ...     q = deque(x)
    ...     return q.popleft(), list(q)
    >>> solve(['a', 'b'])
    ('a', ['b'])
    >>> solve(['a'])
    ('a', [])

A deque handles end operations efficiently. An empty queue needs a separate waiting policy.

## 245 Retain a bounded history

Keep the last two events. Run `python -m lessons.workshop 245`.

    >>> from collections import deque
    >>> def solve(x):
    ...     return list(deque(x, maxlen=2))
    >>> solve([1, 2])
    [1, 2]
    >>> solve([1, 2, 3])
    [2, 3]

Capacity bounds memory by discarding old entries. This policy loses audit history.

## 246 Locate a heap parent

Navigate a complete binary tree stored in a zero-based array. Run `python -m lessons.workshop 246`.

    >>> def solve(x):
    ...     return (x - 1) // 2 if x else None
    >>> solve(4)
    1
    >>> solve(0) is None
    True

The root has no parent. Sparse trees need explicit links.
