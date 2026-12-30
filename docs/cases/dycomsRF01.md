# DYCOMS-II RF01 stratocumulus

Case `dycomsRF01` (`cases/layer3/dycomsRF01`).

The nocturnal marine stratocumulus of DYCOMS-II research flight 1 (Stevens et al. 2005) runs for 4 h
with coalescence. The case verifies a cloud with drizzle and radiative cooling against the baseline
ensemble, with a Kessler bulk control.

## Physics

- Condensation and evaporation, coalescence and sedimentation of super-droplets.
- Radiative cooling from ERF's `Simple` radiation model, which needs every box to span the column.
- Surface layer with prescribed fluxes: friction velocity 0.25 m s$^{-1}$, potential-temperature flux
  0.0122 K m s$^{-1}$, vapour flux 3.796e-5 kg kg$^{-1}$ m s$^{-1}$.
- Large-scale subsidence. The deck has no Coriolis force (`erf.use_coriolis = false`, as ERF's own
  deck), so its geostrophic wind profile has no effect.
- Control: the `Kessler` moisture model in the same set-up.
- Set-up: ERF's `DYCOMS2RF01` problem, with the sounding of ERF's test of that name.

## Set-up

| Quantity | Value |
|---|---|
| domain | 1600 m x 1600 m x 1600 m, periodic in x and y, surface layer at the bottom, slip wall at the top |
| grid | 16 x 16 x 160 cells (dx = dy = 100 m, dz = 10 m) |
| time step | 0.6 s |
| duration | 14400 s (24000 steps) |
| turbulence | Smagorinsky, $C_s$ = 0.17 |
| output | data logs every 60 s, plotfiles every 300 s without super-droplets |

| Aerosol mode (NH4HSO4, log-normal in radius) | Number density (m$^{-3}$) | Mean radius (nm) | Geometric standard deviation | Super-droplets per cell |
|---|---|---|---|---|
| 1 | 12.5e7 | 11 | 1.2 | 64 |
| 2 | 6.5e7 | 60 | 1.7 | 64 |

Sweep points:

| Point | Microphysics |
|---|---|
| `sdm` | super-droplets |
| `bulk` | Kessler |

## Metrics

| Metric | Kind | Test | Quantity |
|---|---|---|---|
| `lwp_sdm` | series | ensemble | cloud water path, super-droplets (g m$^{-2}$) |
| `cloud_top_sdm` | series | ensemble | cloud top, super-droplets (m) |
| `qc_sdm` | profile | ensemble | cloud water over 7200-14400 s, super-droplets (g kg$^{-1}$) |
| `ww_sdm` | profile | ensemble | vertical velocity variance over 7200-14400 s, super-droplets (m$^2$ s$^{-2}$) |
| `rwp_sdm` | series | ensemble | rain water path, super-droplets (g m$^{-2}$) |
| `precip_sdm` | scalar | ensemble | surface precipitation at 4 h, super-droplets (mm) |
| `lwp_bulk` | series | ensemble | cloud water path, Kessler (g m$^{-2}$) |
| `qc_bulk` | profile | ensemble | cloud water over 7200-14400 s, Kessler (g kg$^{-1}$) |

- Water paths are the column integrals of the horizontal-mean density times the mean mixing ratio
  (data log `mean`, every 60 s).
- Cloud top is the highest level whose horizontal-mean cloud water exceeds 1e-5 kg kg$^{-1}$.
- Profiles are means over 7200-14400 s. Surface precipitation is the domain mean of the accumulated
  rain in the last plotfile.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

```{include} figures/dycomsRF01.md
```

## Members and cost

- Stochastic: 25 baseline members, 3 test members, 6 rerun members.
- Each point of a member runs as its own job, all at once, and a reduce job (walltime 1 h) reduces
  the member after its points.
- One node per job. Dane: 64 ranks, boxes of 2 x 2 x 160 cells, walltime 8 h. Matrix and Tuolumne:
  boxes of 8 x 8 x 160 cells, walltime 3 h.
- Time per step, from smoke runs of 20 steps (inclusive `ERF::Evolve()` time over 20; "-": not
  measured):

| Point | Dane (s per step) | Matrix (s per step) | Tuolumne (s per step) |
|---|---|---|---|
| `sdm` | 0.226 | 0.044 | 0.061 |
| `bulk` | 0.028 | 0.027 | 0.037 |

- The workflow projects the run time of each point from its smoke run (twice the measured time per
  step times the steps of the run) and stops a case before its runs when the projection exceeds
  what its jobs allow ([cycle](../cycle.md)).

## References

- Stevens, B. et al. (2005). Evaluation of large-eddy simulations via observations of nocturnal marine
  stratocumulus. Mon. Weather Rev. 133, 1443-1462. <https://doi.org/10.1175/MWR2930.1>
