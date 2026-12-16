# Statistical reasoning

Run each example from the root with `python -m lessons.workshop NNN`, replacing NNN with its number.

## 122 Robust centers

Compare median and mean under one large outlier. Replace the outlier with a typical observation.

    >>> import statistics
    >>> from statistics import median, mean
    >>> samples = [2,3,3,4,88]
    >>> median(samples), mean(samples)
    (3, 20)

The median resists an isolated outlier but sorting is more expensive than streaming a mean. A sample with no values has no center.

    >>> try:
    ...     _ = median([])
    ... except statistics.StatisticsError:
    ...     print("rejected")
    rejected

## 123 Weighted rates

Weight group conversion rates by denominators. Compare the pooled rate with a simple average.

    >>> groups = [(1,2),(9,98)]
    >>> def pool(groups):
    ...     return sum(x for x,n in groups)/sum(n for x,n in groups)
    >>> pooled = pool(groups)
    >>> pooled, round(sum(x/n for x,n in groups)/len(groups),3)
    (0.1, 0.296)

Pooling preserves total exposure but can obscure subgroup differences. A denominator of zero makes a group rate undefined.

    >>> try:
    ...     _ = pool([(0,0)])
    ... except ZeroDivisionError:
    ...     print("rejected")
    rejected

## 124 Median absolute deviation

Measure spread around the median. Increase the largest value and see whether the estimate moves.

    >>> from statistics import median
    >>> xs = [1,2,3,4,100]
    >>> center = median(xs)
    >>> median(abs(x-center) for x in xs)
    1

Two median passes trade memory for robustness. A constant sample produces zero scale and cannot normalize deviations by division.

    >>> try:
    ...     _ = 1/median([0,0,0])
    ... except ZeroDivisionError:
    ...     print("rejected")
    rejected

## 125 Conditional probability

Estimate the probability of a real event given an alert. Vary false positives while keeping detected events constant.

    >>> detected, false_alarms, missed = 9, 81, 1
    >>> detected/(detected+false_alarms), detected/(detected+missed)
    (0.1, 0.9)

The confusion table needs only counts but discards score information. Interchanging the denominators gives an incorrect alert probability.

    >>> detected/(detected+false_alarms)==detected/(detected+missed)
    False

## 126 Correlation and shape

Compare a squared relationship with a straight line. Zero linear correlation can coexist with a deterministic relationship.

    >>> import statistics
    >>> from statistics import correlation
    >>> x = [-2,-1,0,1,2]
    >>> round(correlation(x,[v*v for v in x]),5), round(correlation(x,x),5)
    (0.0, 1.0)

Pearson correlation summarizes a linear trend compactly but requires variation in both inputs. A constant predictor has no defined coefficient.

    >>> try:
    ...     _ = correlation(x,[1]*len(x))
    ... except statistics.StatisticsError:
    ...     print("rejected")
    rejected
