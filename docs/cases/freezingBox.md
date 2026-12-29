# Freezing: box

Case `freezingBox` (`cases/layer2/freezingBox`).

This case verifies immersion freezing. We compare the frozen fraction of isothermal boxes at ten
temperatures with the INAS curve of Niemand et al. (2012).

## Physics

- Immersion freezing is the only process. The droplets neither move nor collide.
- The number of ice nucleation active sites per area $n_s$ and the frozen fraction $f$ of droplets
  with an insoluble particle of surface area $A$ are (Niemand et al. 2012)

$$
n_s(T) = a_0 \exp(-a_1 T + a_2), \qquad f(T) = 1 - \exp\left(-A\, n_s(T)\right)
$$

- $T$ is in degrees Celsius, $a_0 = 1$ m-2, $a_1 = 0.517$ per C and $a_2 = 8.934$.
- ERF draws one freezing temperature per droplet from this curve (singular hypothesis). It limits
  the temperature to the range from -36 C to -12 C. A droplet without an active site at -36 C gets
  -38 C.
- A droplet freezes when its temperature is at or below its freezing temperature and the air is
  supersaturated over water.
- Reference: the INAS curve at the temperature of each box.

## Set-up

| Quantity | Value |
|---|---|
| domain | 40 m cube |
| grid | 4 x 4 x 4 cells, periodic in x and y, slip walls in z |
| time step | 0.1 s |
| duration | 30 steps (3 s) |
| super-droplets | 400 per cell, 25600 per box |
| number density | 1e8 m-3 |
| droplet water mass | 4e-13 kg (4.6 um radius) |
| insoluble particle | soil, 4e-13 kg, surface area 2.3e-10 m2 |
| switches | kinematic mode, phase change, no advection or collisions |
| environment | isothermal, water-saturated sounding, surface pressure 1000 hPa |

| Sweep point | Temperature (C) | INAS frozen fraction |
|---|---|---|
| `T-14` | -14 | 0.0024 |
| `T-16` | -16 | 0.0068 |
| `T-18` | -18 | 0.019 |
| `T-20` | -20 | 0.053 |
| `T-22` | -22 | 0.14 |
| `T-24` | -24 | 0.35 |
| `T-26` | -26 | 0.70 |
| `T-28` | -28 | 0.97 |
| `T-30` | -30 | 0.9999 |
| `T-32` | -32 | 1.0000 |

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `frozen_fraction_minus_inas` | series | reference 0 | 0.02 | frozen fraction - INAS curve, against temperature |

- The tolerance is an absolute difference of the fraction.
- With 25600 super-droplets per box, the standard deviation of the binomial noise is at most 0.003.
- The curve uses the box temperature of the first plotfile.

## Figures

```{include} figures/freezingBox.md
```

## Members and cost

- Stochastic: the freezing temperatures are random. One baseline and one test member. An orange
  result is rerun with 4 more test members.
- A member runs the ten temperatures in one job of one node with one rank, on Dane, Matrix and
  Tuolumne (limit 15 min).
- Work per temperature: 25600 super-droplets over 30 steps. This is a small run. The estimate rests
  on the size of the deck, not on a measurement.

## Notes

- The soundings use the saturation pressure of Bolton (1980). `makeSoundings.py` writes them.

## References

- Bolton, D. (1980): The computation of equivalent potential temperature. Mon. Wea. Rev., 108,
  1046-1053, [doi:10.1175/1520-0493(1980)108<1046:TCOEPT>2.0.CO;2](https://doi.org/10.1175/1520-0493%281980%29108%3C1046%3ATCOEPT%3E2.0.CO%3B2).
- Niemand, M., et al. (2012): A particle-surface-area-based parameterization of immersion freezing
  on desert dust particles. J. Atmos. Sci., 69, 3077-3092,
  [doi:10.1175/JAS-D-11-0249.1](https://doi.org/10.1175/JAS-D-11-0249.1).
