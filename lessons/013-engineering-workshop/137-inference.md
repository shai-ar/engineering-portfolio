# Numerical inference

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 137 Stable softmax

Subtract the largest logit before exponentiation. The probability ratio survives the common offset.

    >>> from math import exp
    >>> logits = [1000,1001]
    >>> weights = [exp(x-max(logits)) for x in logits]
    >>> [round(w/sum(weights),3) for w in weights]
    [0.269, 0.731]

## 138 Temperature scaling

Soften a binary decision by increasing temperature. Predict the limiting probability for very high temperatures.

    >>> from math import exp
    >>> [round(1/(1+exp(-2/t)),3) for t in (1,2,10)]
    [0.881, 0.731, 0.55]

## 139 Quantization error

Round to a fixed grid and clip to the representable range. Separate saturation from ordinary rounding error.

    >>> scale = 0.25
    >>> values = [-3,0.4,1.9]
    >>> codes = [max(-8,min(7,round(x/scale))) for x in values]
    >>> codes, [v*scale for v in codes]
    ([-8, 2, 7], [-2.0, 0.5, 1.75])

## 140 Padding overhead

Compare padded positions for a mixed batch and length-bucketed pairs. Smaller batches can also increase dispatch costs.

    >>> lengths = [2,3,7,8]
    >>> def waste(xs):
    ...     return max(xs)*len(xs)-sum(xs)
    >>> waste(lengths), waste(lengths[:2])+waste(lengths[2:])
    (12, 2)

## 141 Causal averaging

Mask future positions by including only the visible prefix. Edit the final value and compare earlier outputs.

    >>> from itertools import accumulate
    >>> def causal(xs):
    ...     return [s/i for i,s in enumerate(accumulate(xs),1)]
    >>> causal([2,4,9]), causal([2,4,0])
    ([2.0, 3.0, 5.0], [2.0, 3.0, 2.0])
