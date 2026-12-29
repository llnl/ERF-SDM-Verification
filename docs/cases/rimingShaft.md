# Riming: falling ice in cloud water

Case `rimingShaft` (`cases/layer2/rimingShaft`).

This case verifies riming together with sedimentation. Ice spheres fall through supercooled
droplets, and we compare their mass with the continuous-collection equation.

## Physics

- An ice particle that falls with speed $v$ through droplets of water content $W$ grows as

$$
\frac{dm}{dz} = -\frac{K W}{v}, \qquad K = E\, A_c\, |v - v_d|
$$

- $A_c$ is the collision area and $v_d$ the fall speed of the droplets.
- The efficiency $E$ is that of Beard and Grover (1974), blended with the column fit of Erfani and
  Mitchell (2017) for prolate particles. The collision area is reduced for ice below the material
  density.
- $v$ follows Boehm, as in Shima et al. (2020). The rime has the density of Heymsfield and Pflaum
  (1985), with the impact velocity of Rasmussen and Heymsfield (1985).
- The particle grows along its polar axis while $1 \le c/a < 1.25$ and along its equatorial axes
  otherwise, so that $c/a$ stays at or above 1.
- Reference: these equations for one sphere, integrated downward (forward Euler, steps of 0.5 m)
  from the injection height.

## Set-up

| Quantity | Value |
|---|---|
| domain | 80 m x 80 m x 1000 m |
| grid | 4 x 4 x 100 cells, periodic in x and y, slip walls in z |
| time step | 0.1 s |
| duration | 300 s (3000 steps); a sphere falls through the column in about 170 s |
| droplets | 10 um radius, 25 super-droplets per cell (40000) |
| ice | spheres of 2 mm diameter, 916.8 kg m-3, 3.8418e-6 kg |
| ice injection | one cell at the top, 2 m-3 s-1, 1 super-droplet per step |
| aerosol | NaCl, 1e-19 kg |
| switches | kinematic mode, collisions (one bin per grid level), advection by flow and gravity |
| phase change | off |
| environment | isothermal -10 C, water-saturated, 1000 hPa at the ground |

| Sweep point | Liquid water content (g m-3) | Droplet number density (m-3) |
|---|---|---|
| `LWC04` | 0.4 | 9.549e7 |
| `LWC07` | 0.7 | 1.671e8 |
| `LWC10` | 1.0 | 2.387e8 |

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `mass_ratio_minus_ode_LWC04` | series | reference 0 | 0.01 | $m/m_0$ - continuous collection, against height |
| `mass_ratio_minus_ode_LWC07` | series | reference 0 | 0.01 | $m/m_0$ - continuous collection, against height |
| `mass_ratio_minus_ode_LWC10` | series | reference 0 | 0.01 | $m/m_0$ - continuous collection, against height |

- Each super-droplet with ice in the last plotfile is compared with the reference at its height. The
  differences are averaged in 20 m height bins.
- The tolerance is an absolute difference of $m/m_0$.
- The collisions are sampled at random. With 400 droplet super-droplets per grid level and about
  1700 collision steps per fall, the sampling noise of $m/m_0$ is below 0.005.
- The environment is frozen, so all spheres follow the same reference curve.

## Figures

```{include} figures/rimingShaft.md
```

## Members and cost

- Stochastic. One baseline and one test member. An orange result is rerun with 4 more test members.
- A member runs the three water contents in one job of one node with one rank, on Dane, Matrix and
  Tuolumne (limit 30 min).
- Work per point: 3000 steps, 40000 droplet super-droplets and up to 3000 ice super-droplets. The
  counts follow from the deck. No run time is measured.

## Notes

- The sounding uses the saturation pressure of Bolton (1980). `makeSoundings.py` writes it.

## References

- Beard, K. V. and S. N. Grover (1974): Numerical collision efficiencies for small raindrops
  colliding with micron size particles. J. Atmos. Sci., 31, 543-550,
  [doi:10.1175/1520-0469(1974)031<0543:NCEFSR>2.0.CO;2](https://doi.org/10.1175/1520-0469%281974%29031%3C0543%3ANCEFSR%3E2.0.CO%3B2).
- Bolton, D. (1980): The computation of equivalent potential temperature. Mon. Wea. Rev., 108,
  1046-1053, [doi:10.1175/1520-0493(1980)108<1046:TCOEPT>2.0.CO;2](https://doi.org/10.1175/1520-0493%281980%29108%3C1046%3ATCOEPT%3E2.0.CO%3B2).
- Erfani, E. and D. L. Mitchell (2017): Growth of ice particle mass and projected area during
  riming. Atmos. Chem. Phys., 17, 1241-1257,
  [doi:10.5194/acp-17-1241-2017](https://doi.org/10.5194/acp-17-1241-2017).
- Heymsfield, A. J. and J. C. Pflaum (1985): A quantitative assessment of the accuracy of techniques
  for calculating graupel growth. J. Atmos. Sci., 42, 2264-2274,
  [doi:10.1175/1520-0469(1985)042<2264:AQAOTA>2.0.CO;2](https://doi.org/10.1175/1520-0469%281985%29042%3C2264%3AAQAOTA%3E2.0.CO%3B2).
- Rasmussen, R. M. and A. J. Heymsfield (1985): A generalized form for impact velocities used to
  determine graupel accretional densities. J. Atmos. Sci., 42, 2275-2279,
  [doi:10.1175/1520-0469(1985)042<2275:AGFFIV>2.0.CO;2](https://doi.org/10.1175/1520-0469%281985%29042%3C2275%3AAGFFIV%3E2.0.CO%3B2).
- Shima, S., Y. Sato, A. Hashimoto and R. Misumi (2020): Predicting the morphology of ice particles
  in deep convection using the super-droplet method. Geosci. Model Dev., 13, 4107-4157,
  [doi:10.5194/gmd-13-4107-2020](https://doi.org/10.5194/gmd-13-4107-2020).
