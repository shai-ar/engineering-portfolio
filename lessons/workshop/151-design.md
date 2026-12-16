# Domain design

## 151 Immutable value objects

Run `python -m lessons.workshop 151` from the portfolio root.

Represent money in minor units. Returning a new value prevents alias mutation but requires explicit currency conversion outside this object.

    >>> from dataclasses import dataclass
    >>> @dataclass(frozen=True)
    ... class Money:
    ...     amount: int
    ...     unit: str
    ...     def add(self, other):
    ...         if self.unit != other.unit:
    ...             raise ValueError('currency mismatch')
    ...         return Money(self.amount+other.amount,self.unit)
    >>> price = Money(80,'EUR')
    >>> price.add(Money(20,'EUR')).amount, price.amount
    (100, 80)
    >>> try:
    ...     price.add(Money(10,'USD'))
    ... except ValueError as error:
    ...     print(error)
    currency mismatch

## 152 State transitions

Run `python -m lessons.workshop 152` from the portfolio root.

Keep legal transitions in a table so new commands are reviewable. The table cannot arbitrate concurrent writes without a version check.

    >>> edges = {('new','pay'):'paid', ('paid','send'):'sent'}
    >>> def transition(state, command):
    ...     return edges.get((state,command),'refused')
    >>> transition(transition('new','pay'),'send')
    'sent'
    >>> transition('new','send')
    'refused'

## 153 Strategy selection

Run `python -m lessons.workshop 153` from the portfolio root.

Inject a fee function into checkout to change pricing without branching on customer type. Validate the output since a strategy can return an invalid quote.

    >>> def quote(amount, fee):
    ...     cost = fee(amount)
    ...     if type(cost) is not int or cost<0:
    ...         raise ValueError('invalid fee')
    ...     return amount+cost
    >>> quote(100,lambda x:x//10)
    110
    >>> try:
    ...     quote(100,lambda x:-1)
    ... except ValueError as error:
    ...     print(error)
    invalid fee

## 154 Repository ports

Run `python -m lessons.workshop 154` from the portfolio root.

Keep lookup behind a callable so domain code can use a memory fixture. Missing records are distinct from zero balances. A dictionary cannot model transaction isolation.

    >>> def can_spend(lookup, key, amount):
    ...     balance = lookup(key)
    ...     return balance is not None and 0 < amount <= balance
    >>> lookup = {'a':10}.get
    >>> can_spend(lookup,'a',10)
    True
    >>> can_spend(lookup,'missing',1), can_spend(lookup,'a',11)
    (False, False)
