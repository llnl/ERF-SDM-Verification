# Warm cumulus congestus, 3D

Case `congestus3D` (`cases/layer3/congestus3D`).

A warm cumulus congestus grows under a spatial heating and moistening source in three dimensions.
The case verifies a deepening, raining cloud against the baseline ensemble, with a Kessler bulk
control.

## Physics

- Condensation and evaporation, coalescence and sedimentation of super-droplets.
- Coalescence uses the Hall kernel with the terminal-velocity difference.
- Spatial source: heating rate 1e-3 K s$^{-1}$ and moistening rate 4e-7 kg kg$^{-1}$ s$^{-1}$ before
  3600 s, then 3e-3 K s$^{-1}$ and 1e-6 kg kg$^{-1}$ s$^{-1}$.
- Surface layer with friction velocity 0.28 m s$^{-1}$ and no heat or vapour flux.
- Control: the `Kessler` moisture model in the same set-up.
- Set-up: ERF's `SDM_Congestus3D` problem.

## Set-up

| Quantity | Value |
|---|---|
| domain | 6.4 km x 6.4 km x 10 km, periodic in x and y, surface layer at the bottom, slip wall at the top |
| grid | 128 x 128 x 200 cells (dx = dy = dz = 50 m) |
| time step | 0.5 s |
| duration | 8500 s (17000 steps) |
| turbulence | Smagorinsky, $C_s$ = 0.17 |
| output | data logs every 60 s, plotfiles every 300 s without super-droplets |

| Aerosol mode (NH4HSO4, log-normal in radius) | Number density (m$^{-3}$) | Mean radius (nm) | Geometric standard deviation | Super-droplets per cell |
|---|---|---|---|---|
| 1 | 9.0e7 | 30 | 1.28 | 64 |
| 2 | 1.5e7 | 140 | 1.75 | 64 |

Sweep points:

| Point | Microphysics |
|---|---|
| `sdm` | super-droplets |
| `bulk` | Kessler |

## Metrics

| Metric | Kind | Test | Quantity |
|---|---|---|---|
| `lwp_sdm` | series | ensemble | cloud water path, super-droplets (g m$^{-2}$) |
| `rwp_sdm` | series | ensemble | rain water path, super-droplets (g m$^{-2}$) |
| `cloud_top_sdm` | series | ensemble | cloud top, super-droplets (m) |
| `precip_sdm` | scalar | ensemble | surface precipitation at 8500 s, super-droplets (mm) |
| `qc_sdm` | profile | ensemble | cloud water over 6000-8500 s, super-droplets (g kg$^{-1}$) |
| `qr_sdm` | profile | ensemble | rain water over 6000-8500 s, super-droplets (g kg$^{-1}$) |
| `lwp_bulk` | series | ensemble | cloud water path, Kessler (g m$^{-2}$) |
| `cloud_top_bulk` | series | ensemble | cloud top, Kessler (m) |
| `precip_bulk` | scalar | ensemble | surface precipitation at 8500 s, Kessler (mm) |

- Water paths are the column integrals of the horizontal-mean density times the mean mixing ratio
  (data log `mean`, every 60 s).
- Cloud top comes from the plotfiles; a cell is cloudy above 1e-5 kg kg$^{-1}$ of cloud water.
- Profiles are means over 6000-8500 s. Surface precipitation is the domain mean of the accumulated
  rain in the last plotfile.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

```{include} figures/congestus3D.md
```

## Members and cost

- Stochastic: 25 baseline members, 3 test members, 6 rerun members.
- Each point of a member runs as its own job, all at once, and a reduce job (walltime 1 h) reduces
  the member after its points.
- Dane: 8 nodes and 512 ranks per job, boxes of 8 x 4 x 200 cells, walltime 24 h. The `sdm` point runs
  as a chain of three jobs that restart from checkpoints written every 2000 steps.
- Matrix and Tuolumne: 4 nodes per job, boxes of 32 x 32 x 200 cells, walltime 12 h.
- Time per step, from smoke runs (inclusive `ERF::Evolve()` time over the steps of the smoke run: 200
  steps on Tuolumne, 20 on Dane; "-": not measured). The start-up and the final plotfile weigh on a
  short smoke run, so the case runs 200 smoke steps.

| Point | Dane (s per step) | Matrix (s per step) | Tuolumne (s per step) |
|---|---|---|---|
| `sdm` | 2.1 | - | 0.26 |
| `bulk` | 0.08 | - | 0.042 |

- Run time of a whole point, mean of the three test members on Tuolumne (17000 steps):

| Point | Run time (h) | Time per step (s) |
|---|---|---|
| `sdm` | 0.88 | 0.186 |
| `bulk` | 0.18 | 0.038 |

- The workflow projects the run time of each point from its smoke run (twice the measured time per
  step times the steps of the run) and stops a case before its runs when the projection exceeds
  what its jobs allow ([cycle](../cycle.md)).

## References

- None: the set-up is that of ERF's `SDM_Congestus3D` problem.
