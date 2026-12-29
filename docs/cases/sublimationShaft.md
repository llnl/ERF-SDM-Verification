# Deposition and sublimation: falling ice

Case `sublimationShaft` (`cases/layer2/sublimationShaft`).

This case verifies sublimation together with sedimentation. Ice spheres fall through air that is
subsaturated over ice, and we compare their mass with the diffusion equation of one falling sphere.

## Physics

- A falling ice sphere loses mass by vapour diffusion:

$$
\frac{dm}{dt} = \frac{4\pi C (S_i - 1) f}{F_k + F_d}, \qquad
F_k = \left(\frac{L_s}{R_v T} - 1\right) \frac{L_s}{K_a T}, \qquad
F_d = \frac{R_v T}{D_v e_{si}}
$$

- $C$ is the capacitance (the radius of the sphere), $S_i$ the saturation ratio over ice, $L_s$ the
  latent heat of sublimation and $e_{si}$ the saturation pressure over ice.
- The ventilation factor is $f = 1 + 0.14 X^2$ for $X \le 1$ and $f = 0.86 + 0.28 X$ otherwise,
  $X = \mathrm{Sc}^{1/3} \mathrm{Re}^{1/2}$.
- The terminal velocity follows Boehm, as in Shima et al. (2020). The sphere keeps its density.
- Reference: $dm/dz = (dm/dt)/v$, integrated (forward Euler, steps of 2 m) downward from the middle
  of the injection box, with the constants of ERF.

## Set-up

| Quantity | Value |
|---|---|
| domain | 80 m x 80 m x 1000 m |
| grid | 4 x 4 x 100 cells, periodic in x and y, slip walls in z |
| time step | 0.5 s |
| duration | 1000 s (2000 steps) |
| injection | one cell at the top, 50 m-3 s-1, 4 super-droplets per step |
| ice | spheres of 0.35 mm diameter, 916.8 kg m-3, 2.058e-8 kg |
| aerosol | NaCl, 1e-19 kg |
| switches | kinematic mode (frozen environment), phase change, advection by flow and gravity |
| collisions | off |
| environment | isothermal -15 C, hydrostatic, 1000 hPa at the ground |

| Sweep point | Relative humidity over ice (%) |
|---|---|
| `RH75` | 75 |
| `RH82` | 82 |
| `RH90` | 90 |

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `ice_fraction_minus_ode_RH75` | series | reference 0 | 0.01 | ice mass fraction - equation, against height |
| `ice_fraction_minus_ode_RH82` | series | reference 0 | 0.01 | ice mass fraction - equation, against height |
| `ice_fraction_minus_ode_RH90` | series | reference 0 | 0.01 | ice mass fraction - equation, against height |

- The mean ice mass fraction of the super-droplets with ice in 20 m height bins of the last plotfile
  is compared with the reference at the bin centre.
- Bins above the injection height, and bins where the reference is below 0.05, are not compared.
- The tolerance is an absolute difference of the fraction.
- The environment is frozen, so the profile is steady once the first spheres have crossed the column.

## Figures

```{include} figures/sublimationShaft.md
```

## Members and cost

- Deterministic. One baseline and one test member.
- A member runs the three humidities in one job of one node with one rank, on Dane, Matrix and
  Tuolumne (limit 30 min).
- Work per point: 2000 steps and 8000 injected super-droplets. The count follows from the deck. No
  run time is measured.

## Notes

- The soundings use the saturation pressure over ice of ERF. `makeSoundings.py` writes them.

## References

- Shima, S., Y. Sato, A. Hashimoto and R. Misumi (2020): Predicting the morphology of ice particles
  in deep convection using the super-droplet method. Geosci. Model Dev., 13, 4107-4157,
  [doi:10.5194/gmd-13-4107-2020](https://doi.org/10.5194/gmd-13-4107-2020).
