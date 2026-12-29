# Aggregation: box

Case `iceAggregationBox` (`cases/layer2/iceAggregationBox`).

Aggregation of ice super-particles by differential sedimentation in a well-mixed box. It verifies
ice-ice collisions, with the ice fall speeds, against the baseline ensemble and the conservation of
ice mass.

## Physics

- Aggregation follows the collection equation for the ice particles, with the gravitational kernel
  that ERF uses for ice pairs,

  $$
  K_{ij} = E_{\mathrm{agg}} \left(\sqrt{A_i} + \sqrt{A_j}\right)^2 |v_i - v_j|,
  $$

  with fall speeds $v$ (ERF's default ice fall-speed model, `IceBohm`) and area

  $$
  A = \pi\, a \max(a, c) \left(\frac{\rho}{\rho_{\mathrm{ice}}}\right)^{k},
  \qquad k = e^{-c/a},
  $$

  for a spheroid with equatorial radius $a$, polar radius $c$, apparent density $\rho$ and
  solid-ice density $\rho_{\mathrm{ice}}$.
- The aggregation efficiency $E_{\mathrm{agg}}$ is the constant 0.1.
- Reference: none, the baseline ensemble. The case has no analytic solution; the ice mass is
  conserved.
- The set-up is the box test of Brdar and Seifert (2018), Sec. 2.4.1.

## Set-up

| Quantity | Value |
|---|---|
| domain | 100 m x 100 m x 100 m, periodic in x and y, slip walls at the bottom and top |
| grid | 4 x 4 x 4 cells of 25 m |
| coalescence box | the whole domain ($10^6$ m$^3$) |
| super-droplets | 128 per cell, 8192 in the box, constant multiplicity |
| initial distribution | exponential in ice mass; apparent density 100 kg m$^{-3}$ |
| solute | NaCl, 1e-22 kg per particle |
| switches | aggregation and fall speed only: no phase change, no motion of the super-droplets, no Brownian collisions |

Sweep points:

| Point | Mean ice mass (kg) | Number (m$^{-3}$) | Ice water content (g m$^{-3}$) | Time step (s) | Duration (s) |
|---|---|---|---|---|---|
| `fast` | 1.19047619e-9 | 8.4e5 | 1 | 1 | 15000 |
| `slow` | 5.0e-11 | 2.0e5 | 0.01 | 10 | 300000 |

- `include_advection = true` gives each particle its fall speed. `advect_with_flow` and
  `advect_with_gravity` are false, so positions stay fixed.

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `g_fast_2000` | spectrum | ensemble | - | fast: ice $g(\ln R)$ at 2000 s (g m$^{-3}$) |
| `g_fast_5000` | spectrum | ensemble | - | fast: ice $g(\ln R)$ at 5000 s (g m$^{-3}$) |
| `g_fast_15000` | spectrum | ensemble | - | fast: ice $g(\ln R)$ at 15000 s (g m$^{-3}$) |
| `number_ratio_fast_5000` | scalar | ensemble | - | fast: $N$(5000 s) / $N$(0) |
| `mass_ratio_fast_15000` | scalar | invariant | 1e-9 | fast: ice mass (15000 s) / (0) |
| `g_slow_100000` | spectrum | ensemble | - | slow: ice $g(\ln R)$ at 1e5 s (g m$^{-3}$) |
| `g_slow_200000` | spectrum | ensemble | - | slow: ice $g(\ln R)$ at 2e5 s (g m$^{-3}$) |
| `g_slow_300000` | spectrum | ensemble | - | slow: ice $g(\ln R)$ at 3e5 s (g m$^{-3}$) |
| `number_ratio_slow_300000` | scalar | ensemble | - | slow: $N$(3e5 s) / $N$(0) |
| `mass_ratio_slow_300000` | scalar | invariant | 1e-9 | slow: ice mass (3e5 s) / (0) |

- The spectra are of ice mass per unit $\ln R$, with $R$ the radius of the solid-ice sphere of the
  same mass, on 160 radii spaced geometrically from 2 um to 10 mm.
- ERF writes them with a Gaussian kernel in $\ln R$ of width $0.62\, N_{\mathrm{SD}}^{-1/5}$.
- The mass ratio is a conserved quantity, with a tolerance at round-off level.

## Figures

```{include} figures/iceAggregationBox.md
```

## Members and cost

- Stochastic: 50 baseline members, 5 test members, 10 rerun members, 2 members per job; each
  member runs both sweep points.
- One node and one rank per job on Dane, Matrix and Tuolumne; walltime limit 1 h.
- Each member advances 8192 super-droplets over 15000 steps (`fast`) and 30000 steps (`slow`). No
  measured timings are recorded in the case; the job limit allows 30 min per member.

## Notes

- The spectrum figure of the fast regime shows the times of Fig. 5 of Brdar and Seifert (2018): 0,
  2000, 5000 and 15000 s. Their figure compares several super-droplet numbers; this case runs one
  (8192 in the box).
- The super-droplets do not move, so the walls do not change the result. With a periodic z
  direction, the deposition of the super-droplets onto this one-box mesh fails an assertion in
  ERF (`ERFPCParticleToMesh.H`) on Dane and gives NaN on Matrix.
- The aggregation efficiency of 0.1 is constant, so the times are longer than in the box test of
  Brdar and Seifert (2018).

## References

- Brdar, S. and Seifert, A. (2018). McSnow: a Monte-Carlo particle model for riming and
  aggregation of ice particles in a multidimensional microphysical phase space. J. Adv. Model.
  Earth Syst. 10, 187-206. <https://doi.org/10.1002/2017MS001167>
