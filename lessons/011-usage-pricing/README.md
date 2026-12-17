# P011 · Usage pricing

[Engineering lessons](../README.md) · [Workshop catalog](../013-engineering-workshop/README.md)

## What should a correction refund?

A meter revises seven units down to four. Compare the difference between invoices with the price of three new units. Run `python -m lessons P011` from the portfolio root.

```pycon
>>> from lab.rating import Tier, rate
>>> def bill(units):
...     return rate(units, [Tier(3, 10), Tier(5, 6)], 2)
>>> bill(7), bill(4)
(46, 36)
>>> bill(7) - bill(4), bill(3)
(10, 30)
>>> sum(map(bill, [2, 2, 3])) - bill(7)
24
```

Reversing the last three units removes two charges of two and one charge of six. Starting a new period would reset the tiers. Persist the original tariff and period when replaying a correction. The [rating function](../../lab/rating.py) assumes integer quantities.

## Experiments and verification

Run `PYTHONPATH=tests python -m unittest -v test_rating_lessons.Rating.test_marginal_price`
from the repository root. Replace the last component with any method below.
Run the batch with `python -m unittest discover -s tests -p test_rating_lessons.py -v`.
All amounts are synthetic integer minor units. The first three units cost ten each,
the next two cost six and every additional unit costs two.

| Method | Question | Expected result and variation |
|---|---|---|
| test_marginal_price | Which unit first receives the discount? | Differencing consecutive invoices reveals a drop at unit four. Shift the first limit to two. |
| test_window_reset | Can independently rated windows be added? | Resetting the tiers costs 70 versus 46 for aggregate usage. Try one window. |
| test_late_correction | How much should be credited when usage falls from seven to four? | Repricing gives a credit of ten. Pricing three units from zero would overcredit by twenty. |
| test_tariff_migration | Who pays more under a flat price of seven? | The first increase occurs at seven units. Lower the flat price and recompute the crossover. |

These exercises assume a single billing period and currency. Meter deduplication,
tax rules and ledger posting require separate controls.
