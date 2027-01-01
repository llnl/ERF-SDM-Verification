# Cold cumulus congestus, 3D

Case `congestusCold3D` (`cases/layer3/congestusCold3D`).

A cumulus congestus with ice grows under a heating and moistening source in three dimensions. The case
verifies the warm and cold processes together against the baseline ensemble, with a Morrison bulk
control.

## Physics

- Warm processes: condensation and evaporation, coalescence (Hall kernel) and sedimentation.
- Cold processes: freezing (homogeneous only), deposition and sublimation, riming, aggregation and
  melting; vapour mass changes include ventilation.
- Spatial source: heating rate 9e-3 K s$^{-1}$ and moistening rate 1e-6 kg kg$^{-1}$ s$^{-1}$ at the
  source centre, with a vertical e-folding height of 2000 m.
- Surface layer with friction velocity 0.28 m s$^{-1}$ and no heat or vapour flux.
- Control: the `Morrison` moisture model in the same set-up.
- Set-up: ERF's `SDM_Congestus3D_cold` problem, with the sounding of `congestusCold2D`.

## Set-up

| Quantity | Value |
|---|---|
| domain | 6.4 km x 6.4 km x 15 km, periodic in x and y, surface layer at the bottom, slip wall at the top |
| grid | 128 x 128 x 300 cells (dx = dy = dz = 50 m) |
| time step | 0.25 s |
| duration | 12500 s (50000 steps) |
| turbulence | Smagorinsky, $C_s$ = 0.17 |
| output | data logs every 60 s, plotfiles every 1800 s without super-droplets |

| Aerosol mode (NH4HSO4, log-normal in radius) | Number density (m$^{-3}$) | Mean radius (nm) | Geometric standard deviation | Super-droplets per cell |
|---|---|---|---|---|
| 1 | 9.0e7 | 30 | 1.28 | 64 |
| 2 | 1.5e7 | 140 | 1.75 | 64 |

Sweep points:

| Point | Microphysics |
|---|---|
| `sdmIce` | super-droplets with ice |
| `bulk` | Morrison |

## Metrics

| Metric | Kind | Test | Quantity |
|---|---|---|---|
| `lwp_sdmIce` | series | ensemble | cloud water path, super-droplets with ice (g m$^{-2}$) |
| `rwp_sdmIce` | series | ensemble | rain water path, super-droplets with ice (g m$^{-2}$) |
| `iwp_sdmIce` | series | ensemble | ice water path, super-droplets with ice (g m$^{-2}$) |
| `cloud_top_sdmIce` | series | ensemble | cloud top, super-droplets with ice (m) |
| `precip_sdmIce` | scalar | ensemble | surface precipitation at 12500 s, liquid equivalent, super-droplets with ice (mm) |
| `qc_sdmIce` | profile | ensemble | cloud water over 10000-12500 s, super-droplets with ice (g kg$^{-1}$) |
| `qr_sdmIce` | profile | ensemble | rain water over 10000-12500 s, super-droplets with ice (g kg$^{-1}$) |
| `qice_sdmIce` | profile | ensemble | ice mixing ratio over 10000-12500 s, super-droplets with ice (g kg$^{-1}$) |
| `lwp_bulk` | series | ensemble | cloud water path, Morrison (g m$^{-2}$) |
| `rwp_bulk` | series | ensemble | rain water path, Morrison (g m$^{-2}$) |
| `iwp_bulk` | series | ensemble | ice water path, Morrison (g m$^{-2}$) |
| `cloud_top_bulk` | series | ensemble | cloud top, Morrison (m) |
| `precip_bulk` | scalar | ensemble | surface precipitation at 12500 s, liquid equivalent, Morrison (mm) |
| `qc_bulk` | profile | ensemble | cloud water over 10000-12500 s, Morrison (g kg$^{-1}$) |
| `qr_bulk` | profile | ensemble | rain water over 10000-12500 s, Morrison (g kg$^{-1}$) |
| `qice_bulk` | profile | ensemble | ice mixing ratio over 10000-12500 s, Morrison (g kg$^{-1}$) |

- Water paths are the column integrals of the horizontal-mean density times the mean mixing ratio
  (data log `mean`, every 60 s). Ice is the sum of cloud ice, snow and graupel.
- Profiles are means over 10000-12500 s. Surface precipitation is the domain mean of the accumulated
  liquid and ice, as liquid water, in the last plotfile.
- Cloud top comes from the plotfiles; a cell is cloudy above 1e-5 kg kg$^{-1}$ of liquid and ice
  condensate.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

```{include} figures/congestusCold3D.md
```

## Members and cost

- Stochastic: 25 baseline members, 3 test members, 6 rerun members.
- Each point of a member runs as its own job, all at once, and a reduce job (walltime 1 h) reduces
  the member after its points.
- Four nodes per job on Matrix, boxes of 32 x 32 x 300 cells; eight nodes on Tuolumne, boxes of
  32 x 16 x 300 cells. The case has no Dane entry. On Matrix, eight nodes with boxes of 32 x 16 x 300
  cells gave non-finite temperatures in the first step of both points.
- Walltime: 24 h per job for `sdmIce`, which runs as a chain of two jobs that restart from checkpoints
  written every 12500 steps; 8 h for `bulk`.
- Time per step, from smoke runs of 20 steps (inclusive `ERF::Evolve()` time over 20; "-": not
  measured):

| Point | Dane (s per step) | Matrix (s per step) | Tuolumne (s per step) |
|---|---|---|---|
| `sdmIce` | - | - | 0.51 |
| `bulk` | - | - | 0.076 |

- The workflow projects the run time of each point from its smoke run (twice the measured time per
  step times the steps of the run) and stops a case before its runs when the projection exceeds
  what its jobs allow ([cycle](../cycle.md)). A first smoke run of `sdmIce` measured 0.88 s per
  step; the time per step of a 20-step smoke run varies between runs.

## References

- None: the set-up is that of ERF's `SDM_Congestus3D_cold` problem.
