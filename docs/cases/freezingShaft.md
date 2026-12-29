# Freezing: rising column

Case `freezingShaft` (`cases/layer2/freezingShaft`).

This case verifies immersion freezing in a moving population. Droplets rise through a column that
cools with height, and we compare their frozen fraction with the INAS curve of Niemand et al. (2012).

## Physics

- The frozen fraction of droplets with an insoluble particle of surface area $A$, cooled to $T$
  (degrees Celsius), is (Niemand et al. 2012)

$$
f(T) = 1 - \exp\left(-A\, n_s(T)\right), \qquad n_s(T) = a_0 \exp(-a_1 T + a_2)
$$

- $a_0 = 1$ m-2, $a_1 = 0.517$ per C and $a_2 = 8.934$.
- ERF draws one freezing temperature per droplet from this curve and limits it to the range from
  -36 C to -12 C. A droplet freezes when its temperature is at or below that value and the air is
  supersaturated over water.
- Reference: $f$ at the temperature of each droplet at its last phase change, one time step below its
  height ($z - w\,\Delta t$). It is 0 above -12 C.

## Set-up

| Quantity | Value |
|---|---|
| domain | 80 m x 80 m x 4000 m |
| grid | 4 x 4 x 100 cells, periodic in x and y, slip walls in z |
| time step | 0.5 s |
| duration | 1600 s (3200 steps) |
| injection | box of 20 m x 20 m x 20 m at the ground, 50 m-3 s-1, 80 super-droplets per step |
| updraft | prescribed, 2 m/s |
| droplets | 10 um radius (4.189e-12 kg of water) |
| insoluble particle | soil, 4e-13 kg, surface area 2.3e-10 m2 |
| switches | kinematic mode (frozen environment), phase change, no collisions or fall speed |
| environment | -8 C at the ground, lapse rate 8 K per km, water-saturated, 1000 hPa at the ground |

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `frozen_fraction_minus_inas` | series | reference 0 | 0.02 | frozen fraction - INAS curve, against temperature |

- The super-droplets of the last plotfile are binned in height (100 m, from 200 m to 2800 m). The
  metric is the frozen fraction of a bin minus the mean of the reference over its droplets.
- Above 2800 m the column is below water saturation, so it is not compared.
- The tolerance is an absolute difference of the fraction.
- With 8000 super-droplets per bin, the standard deviation of the binomial noise is at most 0.006.

## Figures

```{include} figures/freezingShaft.md
```

## Members and cost

- Stochastic: the freezing temperatures are random. One baseline and one test member. An orange
  result is rerun with 4 more test members.
- One member is one job of one node with one rank, on Dane, Matrix and Tuolumne (limit 30 min).
- Work per member: 3200 steps and 256000 injected super-droplets. The count follows from the deck.
  No run time is measured.

## Notes

- The sounding uses the saturation pressure of Bolton (1980). `makeSoundings.py` writes it.

## References

- Bolton, D. (1980): The computation of equivalent potential temperature. Mon. Wea. Rev., 108,
  1046-1053, [doi:10.1175/1520-0493(1980)108<1046:TCOEPT>2.0.CO;2](https://doi.org/10.1175/1520-0493%281980%29108%3C1046%3ATCOEPT%3E2.0.CO%3B2).
- Niemand, M., et al. (2012): A particle-surface-area-based parameterization of immersion freezing
  on desert dust particles. J. Atmos. Sci., 69, 3077-3092,
  [doi:10.1175/JAS-D-11-0249.1](https://doi.org/10.1175/JAS-D-11-0249.1).
