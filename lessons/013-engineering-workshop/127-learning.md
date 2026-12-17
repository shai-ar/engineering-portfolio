# Model training fundamentals

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 127 Group-safe splits

Keep observations from one entity together. Check the intersection after splitting on group membership.

    >>> rows = [('a',1),('b',2),('a',3),('c',4)]
    >>> train = [(k,v) for k,v in rows if k!='a']
    >>> test = [(k,v) for k,v in rows if k=='a']
    >>> len(train), len(test), {k for k,_ in train}.isdisjoint(k for k,_ in test)
    (2, 2, True)

## 128 Training-only scaling

Fit the scaler using training data. A held-out point can legitimately exceed the training range.

    >>> training = [2,4,6]
    >>> lo, hi = min(training), max(training)
    >>> [(x-lo)/(hi-lo) for x in [2,4,8]]
    [0.0, 0.5, 1.5]

## 129 Least squares

Fit a straight line to synthetic measurements. Predict a held-out point and compare with interpolation.

    >>> from statistics import linear_regression
    >>> slope, intercept = linear_regression([1,2,3],[3,5,7])
    >>> slope, intercept, slope*4+intercept
    (2.0, 1.0, 9.0)

## 130 One gradient update

Minimize squared error for a scalar weight. Increase the step size until the next loss grows.

    >>> weight, target, step = 0, 4, 0.25
    >>> new = weight-step*2*(weight-target)
    >>> (weight-target)**2, (new-target)**2
    (16, 4.0)

## 131 Regularized coefficients

Shrink a through-origin least squares estimate by penalizing its squared coefficient. Compare with zero penalty.

    >>> x, y = [1,2], [3,6]
    >>> xy = sum(a*b for a,b in zip(x,y))
    >>> xx = sum(a*a for a in x)
    >>> [xy/(xx+penalty) for penalty in (0,5,10)]
    [3.0, 1.5, 1.0]
