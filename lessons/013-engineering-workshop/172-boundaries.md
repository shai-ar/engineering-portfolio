# Architecture boundaries

## 172 Layer dependencies

Run `python -m lessons.workshop 172` from the portfolio root.

Validate a static module graph against permitted imports. Direct edges are cheap to audit but dynamic loading remains outside the model.

    >>> allowed = {'web':{'service'},'service':{'domain'},'domain':set()}
    >>> def violations(edges):
    ...     return [(a,b) for a,b in edges if b not in allowed.get(a,set())]
    >>> violations([('web','service'),('service','domain')])
    []
    >>> violations([('domain','web')])
    [('domain', 'web')]

## 173 Single-writer ownership

Run `python -m lessons.workshop 173` from the portfolio root.

Route mutations through the service that owns each table. Ownership reduces coupling but cross-domain transactions need coordination.

    >>> owners = {'invoices':'billing','shipments':'dispatch'}
    >>> def permits(service,table):
    ...     return table in owners and owners[table]==service
    >>> permits('billing','invoices')
    True
    >>> permits('dispatch','invoices'), permits('billing','unknown')
    (False, False)

## 174 Strangler migration

Run `python -m lessons.workshop 174` from the portfolio root.

Route explicitly migrated operations to the new implementation. An unknown operation must fail before reaching either backend. Data migration is separate.

    >>> def backend(operation,migrated):
    ...     if operation not in {'read','reserve'}:
    ...         return 'reject'
    ...     return 'new' if operation in migrated else 'legacy'
    >>> backend('read',{'read'}), backend('reserve',{'read'})
    ('new', 'legacy')
    >>> backend('erase',{'erase'})
    'reject'

## 175 Adapter parity

Run `python -m lessons.workshop 175` from the portfolio root.

Compare old and replacement adapters on a shared canonical contract. Shadow comparisons expose drift without routing writes, but fixture coverage limits confidence.

    >>> fixtures = [0,1,25]
    >>> def drift(adapter):
    ...     return [x for x in fixtures if adapter(x)!={'minor':x}]
    >>> drift(lambda n:dict(minor=n))
    []
    >>> drift(lambda n:dict(minor=n*100))
    [1, 25]

## 176 Failure-domain placement

Run `python -m lessons.workshop 176` from the portfolio root.

Spread replicas across zones to survive a single-zone loss. The check ignores capacity and correlated regional outages.

    >>> def survives(zones):
    ...     return bool(zones) and all(len(zones)-zones.count(z)>len(zones)//2 for z in set(zones))
    >>> survives(['a','b','c'])
    True
    >>> survives(['a','a','b'])
    False
