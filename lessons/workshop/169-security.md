# Defensive access controls

## 169 Least privilege inheritance

Run `python -m lessons.workshop 169` from the portfolio root.

Intersect delegated scopes with the parent grant. This prevents privilege amplification but requires a separate revocation mechanism.

    >>> parent = {'report.read','order.read'}
    >>> def grant(request):
    ...     return parent.intersection(request)
    >>> grant({'report.read'})
    {'report.read'}
    >>> grant({'order.write'})
    set()

## 170 Parameterized equality

Run `python -m lessons.workshop 170` from the portfolio root.

Bind a name as a value so punctuation remains data. Parameters cannot select column names, which require separate validation.

    >>> import sqlite3
    >>> db = sqlite3.connect(':memory:')
    >>> def matches(name):
    ...     return db.execute('SELECT ? = ?', (name,"O'Neil")).fetchone()[0]
    >>> matches("O'Neil")
    1
    >>> matches("O'Neil ")
    0
    >>> db.close()

## 171 Public response projection

Run `python -m lessons.workshop 171` from the portfolio root.

Serialize only approved fields. New internal properties remain private by default, at the cost of explicitly versioning public fields.

    >>> def public(row):
    ...     return {k:row[k] for k in ('sku','label') if k in row}
    >>> record = {'sku':1,'label':'sample','internal_cost':8}
    >>> public(record)
    {'sku': 1, 'label': 'sample'}
    >>> 'internal_cost' in public(record)
    False
