# Composition and lifecycle

## 155 Observer removal

Run `python -m lessons.workshop 155` from the portfolio root.

Publish against a snapshot so callbacks may unsubscribe during delivery. Snapshotting costs a copy per event and does not isolate a failing callback.

    >>> listeners, events = [], []
    >>> def once(event):
    ...     events.append(event)
    ...     listeners.remove(once)
    >>> listeners.append(once)
    >>> def publish(value):
    ...     for callback in tuple(listeners):
    ...         callback(value)
    >>> publish('first')
    >>> events
    ['first']
    >>> publish('second')
    >>> 'second' in events
    False

## 156 Resource ownership

Run `python -m lessons.workshop 156` from the portfolio root.

Use a context manager to close a stream even when parsing fails. Returning an owned resource from inside this scope would leave a closed handle.

    >>> from io import StringIO
    >>> def parse(stream):
    ...     with stream:
    ...         return int(stream.read())
    >>> parse(StringIO('42'))
    42
    >>> broken = StringIO('bad')
    >>> try:
    ...     parse(broken)
    ... except ValueError:
    ...     print(broken.closed)
    True

## 157 Copy boundaries

Run `python -m lessons.workshop 157` from the portfolio root.

A deep copy isolates nested configuration at the cost of traversing the object graph. Shallow copying retains aliases. This fixture has no external handles.

    >>> from copy import deepcopy
    >>> config = {'flags':['safe']}
    >>> isolated = deepcopy(config)
    >>> isolated['flags'].append('debug')
    >>> config
    {'flags': ['safe']}
    >>> shallow = config.copy()
    >>> shallow['flags'].append('debug')
    >>> config['flags']==['safe']
    False
