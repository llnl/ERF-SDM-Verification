# Acceptance tests

Each case compares at most ten metrics: scalars (a water path, a surface precipitation
amount), profiles (a horizontal mean over height), time series and size spectra. Each metric
has one test.

| Test | Compares | Colour |
|---|---|---|
| `reference` | the test members (their mean for a stochastic case) with a reference value or curve | green within the tolerance, orange within twice, red beyond |
| `invariant` | every member with an expected value (a conserved quantity) | as `reference` |
| `baseline` | the test mean with the baseline mean (cases whose output does not depend on the seed) | as `reference` |
| `ensemble` | the test members with the baseline members | see below |

The first three take the largest deviation over the points of a curve, divided by the largest
magnitude of the reference. A metric whose natural reference is zero (the difference between a
simulated and a theoretical fraction) sets `scale` instead, a fixed magnitude that divides the
deviation.

## Ensemble tests

A scalar takes a two-sided $t$ test on the mean, with the baseline standard deviation, and an
$F$ test on the variance; the smaller of the two $p$ values counts.

A curve $y(z)$ takes the largest normalized deviation of the test mean,

$$
D = \sqrt{n_t}\,\max_z \frac{\left|\bar y_t(z) - \bar y_b(z)\right|}{\max\left(s_b(z),\, 0.01 \max_z s_b\right)},
$$

where $n_t$ is the number of test members, $\bar y_t$ and $\bar y_b$ the test and baseline
means and $s_b$ the baseline standard deviation. Its $p$ value comes from 2000 draws of $n_t$
baseline members, each compared with the remaining baseline members in the same way.

## Colours

- The false-alarm rate of a case is 1 %: a $p$ value below $0.01/m$, with $m$ ensemble tests in
  the case, is orange.
- An orange case is rerun with more test members; orange again is red.
- A $p$ value below $10^{-6}$, or a curve deviation above twice the largest of its
  calibration, is red at once.
- Grey means not run, no baseline, or a failure outside the code under test.

## Baselines

A baseline epoch holds the metrics of every member of a baseline cycle, per machine and case.
Before an epoch is signed off, the epochs of the same case on different machines are compared
with each other by the same tests; a stochastic case may differ between CPU and GPU only by
its sampling noise. Acceptance uses the newest signed-off epoch. Nothing re-baselines on its
own.

## Performance

The SDM time per step (the profiler regions of the SDM, without I/O) and the peak memory of
each run are compared with the median of the last ten cycles of the case: orange above the
median by more than three median absolute deviations and 10 %, red above 1.5 times the median.
