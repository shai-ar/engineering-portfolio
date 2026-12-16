# Prediction and decision quality

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 132 Cost-sensitive decisions

Weight missed positives more heavily than unnecessary reviews. Compare two cutoffs on the same labels.

    >>> pairs = [(0.8,1),(0.6,0),(0.5,1),(0.2,0)]
    >>> def cost(t):
    ...     return sum(5 if actual else 1 for score,actual in pairs if (score>=t)!=actual)
    >>> cost(0.7), cost(0.5)
    (5, 1)

## 133 Brier score

Measure squared probability error. Two classifiers can make identical binary decisions with different scores.

    >>> def brier(probs):
    ...     return round(sum((p-y)**2 for p,y in zip(probs,[1,0],strict=True))/2,3)
    >>> brier([0.6,0.4]), brier([0.9,0.1])
    (0.16, 0.01)

## 134 Calibration buckets

Compare mean probability and observed frequency for a group of similar forecasts. Add more outcomes and recompute.

    >>> from statistics import mean
    >>> predictions, outcomes = [0.7,0.8,0.8,0.9], [1,0,1,0]
    >>> mean(predictions), mean(outcomes)
    (0.8, 0.5)

## 135 Pairwise AUC

Count correctly ordered positive-negative pairs, giving tied scores half credit. This direct implementation is quadratic.

    >>> positive, negative = [0.9,0.5], [0.5,0.2]
    >>> credits = [(p>n)+0.5*(p==n) for p in positive for n in negative]
    >>> sum(credits)/len(credits)
    0.875

## 136 Majority baseline

Always predict the dominant label. Compare raw accuracy with average per-class recall on imbalanced data.

    >>> labels = [0]*9+[1]
    >>> correct = labels.count(0)
    >>> recalls = [int(label==0) for label in sorted(set(labels))]
    >>> correct/len(labels), sum(recalls)/len(recalls)
    (0.9, 0.5)
