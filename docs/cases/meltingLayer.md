# Melting: melting layer

Case `meltingLayer` (`cases/layer2/meltingLayer`).

This case verifies melting together with sedimentation. Snowflakes fall through a layer that warms
downward, and we compare their ice mass fraction with the melt-rate equation.

## Physics

- A flake with an ice core melts at the rate of Seifert and Beheng (2006), Eq. 72:

$$
\frac{dm_i}{dt} = -\frac{4\pi C}{L_f}\, f \left[ K_a (T - T_0)
  + \frac{L_v D_v}{R_v} \left( \frac{e_\infty}{T} - \frac{e_{sw}(T_0)}{T_0} \right) \right]
$$

- $C$ is the radius of the spherical ice core and $f$ the ventilation factor:
  $f = 1 + 0.14 X^2$ for $X \le 1$ and $f = 0.86 + 0.28 X$ otherwise, $X = \mathrm{Sc}^{1/3} \mathrm{Re}^{1/2}$.
  The core keeps its apparent density as it shrinks.
- The meltwater stays on the flake. The fall speed blends the speed of the ice core $v_i$
  (Boehm, as in Shima et al. 2020) with that of a raindrop of the flake mass $v_r$, after
  Frick et al. (2013), Eqs. 14 and 15:

$$
v = v_i + (v_r - v_i)\,(0.246\,\ell + 0.754\,\ell^7)
$$

- $\ell$ is the liquid water mass fraction of the flake.
- Reference: $dm_i/dz = (dm_i/dt) / v$, integrated (RK4, steps of 1 m) downward from the middle of
  the injection layer, in the horizontal mean state of the last plotfile.
- Reference points: Mitra et al. (1990) find 99 % of the mass melted 450 m below the 0 C level for
  10 mm flakes at RH 100 %, and 550 m below it at RH 90 % (both 0.6 K per 100 m); the figure of the
  melted percentage marks both.
- Fall speed: the mean fall speed of the flakes of the 10 mm, RH 100 %, 0.6 K per 100 m point in
  melt-fraction bins is compared with the blend above, between the mean speeds of the nearly dry
  ($\ell$ < 0.05) and nearly melted ($\ell$ > 0.95) flakes, with fixed end speeds and with a
  shrinking ice core whose speed scales as $(1 - \ell)^{1/6}$.

## Set-up

| Quantity | Value |
|---|---|
| domain | 80 m x 80 m x 800 m |
| grid | 4 x 4 x 80 cells, periodic in x and y, slip walls in z |
| time step | 0.5 s |
| duration | 1500 s (3000 steps) |
| injection | top layer of cells, 50 m-3 s-1, 1 super-droplet per cell and step |
| flakes | ice spheres of apparent density 20 kg m-3, no liquid water |
| aerosol | NaCl, 1e-19 kg |
| switches | kinematic mode (frozen environment), phase change, advection by flow and gravity |
| collisions | off |
| environment | 0 C at 800 m, warming downward, hydrostatic, surface pressure 1000 hPa |

| Sweep point | Flake diameter (mm) | Relative humidity over water (%) | Lapse rate (K per 100 m) |
|---|---|---|---|
| `D10_RH100_L10` | 10 | 100 | 1.0 |
| `D5_RH100_L10` | 5 | 100 | 1.0 |
| `D5_RH100_L06` | 5 | 100 | 0.6 |
| `D10_RH100_L06` | 10 | 100 | 0.6 |
| `D10_RH95_L06` | 10 | 95 | 0.6 |
| `D10_RH90_L06` | 10 | 90 | 0.6 |

- The soundings use the saturation pressure of Bolton (1980). `makeSoundings.py` writes them.

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `ice_fraction_minus_ode_D10_RH100_L10` | series | reference 0 | 0.01 | ice mass fraction - equation |
| `ice_fraction_minus_ode_D5_RH100_L10` | series | reference 0 | 0.01 | ice mass fraction - equation |
| `ice_fraction_minus_ode_D5_RH100_L06` | series | reference 0 | 0.01 | ice mass fraction - equation |
| `ice_fraction_minus_ode_D10_RH100_L06` | series | reference 0 | 0.01 | ice mass fraction - equation |
| `ice_fraction_minus_ode_D10_RH95_L06` | series | reference 0 | 0.01 | ice mass fraction - equation |
| `ice_fraction_minus_ode_D10_RH90_L06` | series | reference 0 | 0.01 | ice mass fraction - equation |

- Each super-droplet is compared with the reference at its height. The differences are averaged in
  20 m bins of depth below the 0 C level.
- The tolerance is an absolute difference of the ice mass fraction. A correct run is within 0.004 of
  the equation, which is the error of forward Euler at 0.5 s.
- The environment is frozen, so the profile is steady once the first flakes have crossed the column.

## Figures

```{include} figures/meltingLayer.md
```

## Members and cost

- Deterministic. One baseline and one test member.
- A member runs the six sweep points in one job of one node with one rank, on Dane, Matrix and
  Tuolumne (limit 30 min).
- Work per point: 3000 steps and at most 48000 injected super-droplets (16 per step). The count
  follows from the deck. No run time is measured.

## Notes

- A flake with less than 3.8e-24 kg of ice is a drop. The reference sets its ice fraction to 0.

## References

- Bolton, D. (1980): The computation of equivalent potential temperature. Mon. Wea. Rev., 108,
  1046-1053, [doi:10.1175/1520-0493(1980)108<1046:TCOEPT>2.0.CO;2](https://doi.org/10.1175/1520-0493%281980%29108%3C1046%3ATCOEPT%3E2.0.CO%3B2).
- Frick, C., A. Seifert and H. Wernli (2013): A bulk parametrization of melting snowflakes with
  explicit liquid water fraction for the COSMO model. Geosci. Model Dev., 6, 1925-1939,
  [doi:10.5194/gmd-6-1925-2013](https://doi.org/10.5194/gmd-6-1925-2013).
- Mitra, S. K., O. Vohl, M. Ahr and H. R. Pruppacher (1990): A wind tunnel and theoretical study of
  the melting behavior of atmospheric ice particles. IV: Experiment and theory for snow flakes. J.
  Atmos. Sci., 47, 584-591,
  [doi:10.1175/1520-0469(1990)047<0584:AWTATS>2.0.CO;2](https://doi.org/10.1175/1520-0469%281990%29047%3C0584%3AAWTATS%3E2.0.CO%3B2).
- Seifert, A. and K. D. Beheng (2006): A two-moment cloud microphysics parameterization for
  mixed-phase clouds. Part 1: Model description. Meteorol. Atmos. Phys., 92, 45-66,
  [doi:10.1007/s00703-005-0112-4](https://doi.org/10.1007/s00703-005-0112-4).
- Shima, S., Y. Sato, A. Hashimoto and R. Misumi (2020): Predicting the morphology of ice particles
  in deep convection using the super-droplet method. Geosci. Model Dev., 13, 4107-4157,
  [doi:10.5194/gmd-13-4107-2020](https://doi.org/10.5194/gmd-13-4107-2020).
