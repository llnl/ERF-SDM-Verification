# GATE deep convection, reduced domain

Case `gateDeepReduced` (`cases/layer3/gateDeepReduced`).

Deep maritime convection of the GATE case runs for 24 h on a reduced domain of 24 km x 24 km with a
stretched vertical grid. The case verifies the warm and cold processes together against the baseline
ensemble, with a Morrison bulk control.

## Physics

- Warm processes: condensation and evaporation, coalescence (Hall kernel) and sedimentation.
- Cold processes: freezing, deposition and sublimation, riming, aggregation and melting.
- Surface layer with the `rico` bulk fluxes: exchange coefficients 0.001229 (momentum), 0.001094 (heat)
  and 0.001133 (moisture), surface potential temperature 298.7 K and saturation mixing ratio 0.021833.
- Large-scale heating and moistening of ERF's GATE problem, subsidence, geostrophic wind and Coriolis
  force ($f$ = 0.376e-4 s$^{-1}$).
- The deck sets `erf.custom_forcing_uses_primitive_vars = false`: ERF adds the GATE rates to the
  tendencies of $\rho\theta$ and $\rho q_t$ without the factor $\rho$, so the forcing of $\theta$
  and $q_t$ is the rate divided by the density (2.4 times the rate at 10 km, 0.87 times at the
  surface). With the value `true` the forcing is the rate itself, and in 24 h the clouds of this
  domain stay below 6.7 km and form no ice.
- Velocity and temperature are damped in the top 2000 m.
- Control: the `Morrison` moisture model in the same set-up.
- Set-up: ERF's `GATE` problem with the GATE sounding.

## Set-up

| Quantity | Value |
|---|---|
| domain | 24 km x 24 km x 20956 m (`erf.terrain_z_levels`; `geometry.prob_hi` = 21000 m sets the computational height), periodic in x and y, surface layer at the bottom, slip wall at the top |
| grid | 48 x 48 x 230 cells (dx = dy = 500 m, dz stretched from 50 m to 162 m) |
| time step | 0.5 s |
| duration | 86400 s (172800 steps) |
| turbulence | Smagorinsky, $C_s$ = 0.17 |
| output | data logs every 60 s, plotfiles every 1800 s without super-droplets |

| Aerosol mode (NH4HSO4, log-normal in radius) | Number density (m$^{-3}$) | Mean radius (nm) | Geometric standard deviation | Super-droplets per cell |
|---|---|---|---|---|
| 1 | 9.0e7 | 30 | 1.28 | 64 |
| 2 | 1.5e7 | 140 | 1.75 | 64 |

Sweep points:

| Point | Microphysics |
|---|---|
| `sdm` | super-droplets with ice |
| `bulk` | Morrison |

## Metrics

| Metric | Kind | Test | Quantity |
|---|---|---|---|
| `lwp_sdm` | series | ensemble | cloud water path, super-droplets (g m$^{-2}$) |
| `rwp_sdm` | series | ensemble | rain water path, super-droplets (g m$^{-2}$) |
| `iwp_sdm` | series | ensemble | ice water path, super-droplets (g m$^{-2}$) |
| `cloud_cover_sdm` | series | ensemble | cloud cover, super-droplets |
| `cloud_top_sdm` | series | ensemble | cloud top, super-droplets (m) |
| `precip_sdm` | scalar | ensemble | surface precipitation at 24 h, liquid equivalent, super-droplets (mm) |
| `qc_sdm` | profile | ensemble | cloud water over 72000-86400 s, super-droplets (g kg$^{-1}$) |
| `qr_sdm` | profile | ensemble | rain water over 72000-86400 s, super-droplets (g kg$^{-1}$) |
| `qice_sdm` | profile | ensemble | ice mixing ratio over 72000-86400 s, super-droplets (g kg$^{-1}$) |
| `lwp_bulk` | series | ensemble | cloud water path, Morrison (g m$^{-2}$) |
| `rwp_bulk` | series | ensemble | rain water path, Morrison (g m$^{-2}$) |
| `iwp_bulk` | series | ensemble | ice water path, Morrison (g m$^{-2}$) |
| `cloud_cover_bulk` | series | ensemble | cloud cover, Morrison |
| `cloud_top_bulk` | series | ensemble | cloud top, Morrison (m) |
| `precip_bulk` | scalar | ensemble | surface precipitation at 24 h, liquid equivalent, Morrison (mm) |
| `qc_bulk` | profile | ensemble | cloud water over 72000-86400 s, Morrison (g kg$^{-1}$) |
| `qr_bulk` | profile | ensemble | rain water over 72000-86400 s, Morrison (g kg$^{-1}$) |
| `qice_bulk` | profile | ensemble | ice mixing ratio over 72000-86400 s, Morrison (g kg$^{-1}$) |

- Water paths are the column integrals of the horizontal-mean density times the mean mixing ratio
  (data log `mean`, every 60 s). Ice is the sum of cloud ice, snow and graupel.
- Profiles are means over 72000-86400 s. Surface precipitation is the domain mean of the accumulated
  liquid and ice, as liquid water, in the last plotfile.
- Cloud cover and cloud top come from the plotfiles; a cell is cloudy above 1e-5 kg kg$^{-1}$ of liquid
  and ice condensate. The plotfiles of the stretched grid hold uniform computational heights, so the
  reducer maps cloud tops to the physical heights of the data log.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

```{include} figures/gateDeepReduced.md
```

## Members and cost

- Stochastic: 12 baseline members, 3 test members, 6 rerun members.
- Each point of a member runs as its own job, all at once, and a reduce job (walltime 1 h) reduces
  the member after its points.
- Four nodes per job on Matrix and Tuolumne, boxes of 12 x 12 x 230 cells. The case has no Dane entry.
- Walltime: 16 h per job for `sdm`, which runs as a chain of three jobs that restart from checkpoints
  written every 21600 steps; 12 h for `bulk`. A member normally finishes in the first job; the
  later jobs let a member that stopped on a GPU memory fault go on from its last checkpoint.
- Time per step, from smoke runs of 20 steps (inclusive `ERF::Evolve()` time over 20; "-": not
  measured):

| Point | Dane (s per step) | Matrix (s per step) | Tuolumne (s per step) |
|---|---|---|---|
| `sdm` | - | - | 0.16 |
| `bulk` | - | - | 0.092 |

- The workflow projects the run time of each point from its smoke run (twice the measured time per
  step times the steps of the run) and stops a case before its runs when the projection exceeds
  what its jobs allow ([cycle](../cycle.md)).

## References

- Khairoutdinov, M. F., Krueger, S. K., Moeng, C.-H., Bogenschutz, P. A. and Randall, D. A. (2009).
  Large-eddy simulation of maritime deep tropical convection. J. Adv. Model. Earth Syst. 1, 15.
  <https://doi.org/10.3894/JAMES.2009.1.15>
