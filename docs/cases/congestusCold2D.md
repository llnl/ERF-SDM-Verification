# Cold cumulus congestus, 2D

Case `congestusCold2D` (`cases/layer3/congestusCold2D`).

A cumulus congestus with ice grows under a heating and moistening source in a two-dimensional slice.
The case verifies the warm and cold processes together against the baseline ensemble, with a
warm-only point and a Morrison bulk control.

## Physics

- Warm processes: condensation and evaporation, coalescence (Hall kernel) and sedimentation.
- Cold processes: freezing (homogeneous only), deposition and sublimation, riming, aggregation and
  melting; vapour mass changes include ventilation.
- Spatial source: heating rate 9e-3 K s$^{-1}$ and moistening rate 1e-6 kg kg$^{-1}$ s$^{-1}$ at the
  source centre, with a vertical e-folding height of 2000 m.
- Surface layer with friction velocity 0.28 m s$^{-1}$ and no heat or vapour flux.
- Control: the `Morrison` moisture model in the same set-up.
- Set-up: ERF's `SDM_Congestus3D_cold` problem.

## Set-up

| Quantity | Value |
|---|---|
| domain | 6.4 km x 200 m x 15 km, periodic in x and y, surface layer at the bottom, slip wall at the top |
| grid | 128 x 4 x 300 cells (dx = dy = dz = 50 m) |
| time step | 0.25 s |
| duration | 12500 s (50000 steps) |
| turbulence | Smagorinsky, $C_s$ = 0.17 |
| output | data logs every 60 s, plotfiles every 500 s without super-droplets |

| Aerosol mode (NH4HSO4, log-normal in radius) | Number density (m$^{-3}$) | Mean radius (nm) | Geometric standard deviation | Super-droplets per cell |
|---|---|---|---|---|
| 1 | 9.0e7 | 30 | 1.28 | 64 |
| 2 | 1.5e7 | 140 | 1.75 | 64 |

Sweep points:

| Point | Microphysics | Cold processes |
|---|---|---|
| `sdmIce` | super-droplets | yes |
| `sdmWarm` | super-droplets | no |
| `bulk` | Morrison | yes |

## Metrics

| Metric | Kind | Test | Quantity |
|---|---|---|---|
| `lwp_sdmIce` | series | ensemble | cloud water path, super-droplets with ice (g m$^{-2}$) |
| `iwp_sdmIce` | series | ensemble | ice water path, super-droplets with ice (g m$^{-2}$) |
| `precip_sdmIce` | scalar | ensemble | surface precipitation at 12500 s, liquid equivalent, super-droplets with ice (mm) |
| `rwp_sdmIce` | series | ensemble | rain water path, super-droplets with ice (g m$^{-2}$) |
| `qice_sdmIce` | profile | ensemble | ice mixing ratio over 10000-12500 s, super-droplets with ice (g kg$^{-1}$) |
| `lwp_sdmWarm` | series | ensemble | cloud water path, warm super-droplets (g m$^{-2}$) |
| `rwp_sdmWarm` | series | ensemble | rain water path, warm super-droplets (g m$^{-2}$) |
| `lwp_bulk` | series | ensemble | cloud water path, Morrison (g m$^{-2}$) |
| `iwp_bulk` | series | ensemble | ice water path, Morrison (g m$^{-2}$) |
| `precip_bulk` | scalar | ensemble | surface precipitation at 12500 s, liquid equivalent, Morrison (mm) |

- Water paths are the column integrals of the horizontal-mean density times the mean mixing ratio
  (data log `mean`, every 60 s). Ice is the sum of cloud ice, snow and graupel.
- Profiles are means over 10000-12500 s. Surface precipitation is the domain mean of the accumulated
  liquid and ice, as liquid water, in the last plotfile.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

```{include} figures/congestusCold2D.md
```

## Members and cost

- Stochastic: 25 baseline members, 3 test members, 6 rerun members.
- Each point of a member runs as its own job, all at once, and a reduce job (walltime 1 h) reduces
  the member after its points.
- One node per job. Dane: 64 ranks, boxes of 2 x 4 x 300 cells, walltime 24 h; `sdmIce` runs as a chain
  of four jobs and `sdmWarm` as a chain of two, restarting from checkpoints written every 2500 steps.
- Matrix and Tuolumne: boxes of 32 x 4 x 300 cells, walltime 8 h.
- Time per step, from smoke runs of 20 steps (inclusive `ERF::Evolve()` time over 20; "-": not
  measured):

| Point | Dane (s per step) | Matrix (s per step) | Tuolumne (s per step) |
|---|---|---|---|
| `sdmIce` | 1.65 | 0.124 | 0.126 |
| `sdmWarm` | 0.96 | 0.096 | 0.082 |
| `bulk` | 0.12 | 0.047 | 0.059 |

- Run time of a whole point, mean of the three test members on Tuolumne (50000 steps):

| Point | Run time (h) | Time per step (s) |
|---|---|---|
| `sdmIce` | 1.99 | 0.143 |
| `sdmWarm` | 1.25 | 0.090 |
| `bulk` | 1.17 | 0.084 |

- The workflow projects the run time of each point from its smoke run (twice the measured time per
  step times the steps of the run) and stops a case before its runs when the projection exceeds
  what its jobs allow ([cycle](../cycle.md)).

## References

- None: the set-up is that of ERF's `SDM_Congestus3D_cold` problem.
