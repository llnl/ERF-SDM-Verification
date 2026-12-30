# RICO trade cumulus

Case `rico3D` (`cases/layer3/rico3D`).

Warm trade-wind cumulus of the RICO campaign (van Zanten et al. 2011) runs for 24 h in three dimensions
with recycled super-droplets. The case verifies a precipitating shallow cumulus field against the
baseline ensemble, with a Kessler bulk control.

## Physics

- Condensation and evaporation, coalescence and sedimentation of super-droplets.
- Coalescence uses the Hall kernel with the terminal-velocity difference.
- Super-droplets are recycled.
- Surface layer with the RICO bulk fluxes: exchange coefficients 0.001229 (momentum), 0.001094 (heat)
  and 0.001133 (moisture), surface potential temperature 300 K and saturation mixing ratio 0.022.
- Large-scale forcing: heating of -2.8935e-5 K s$^{-1}$, moisture tendency of -1.157e-8 kg kg$^{-1}$
  s$^{-1}$ (cutoff height 2980 m), subsidence of -0.005 m s$^{-1}$ (cutoff height 2260 m), geostrophic
  wind and Coriolis force ($f$ = 0.376e-4 s$^{-1}$).
- Vertical velocity is damped in the top 500 m.
- Control: the `Kessler` moisture model in the same set-up.
- Set-up: ERF's `RICO` problem, with the sounding of the RICO runs.

## Set-up

| Quantity | Value |
|---|---|
| domain | 12.8 km x 12.8 km x 4 km, periodic in x and y, surface layer at the bottom, slip wall at the top |
| grid | 128 x 128 x 100 cells (dx = dy = 100 m, dz = 40 m) |
| time step | 1 s |
| duration | 86400 s (86400 steps) |
| turbulence | Smagorinsky, $C_s$ = 0.17 |
| output | data logs every 60 s, plotfiles every 1800 s without super-droplets |

| Aerosol mode (NH4HSO4, log-normal in radius) | Number density (m$^{-3}$) | Mean radius (nm) | Deck value of `std_radius` | Super-droplets per cell |
|---|---|---|---|---|
| 1 | 9.0e7 | 30 | 0.2469 | 64 |
| 2 | 1.5e7 | 140 | 0.5596 | 64 |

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
| `cloud_cover_sdm` | series | ensemble | cloud cover, super-droplets |
| `cloud_top_sdm` | series | ensemble | cloud top, super-droplets (m) |
| `precip_sdm` | scalar | ensemble | surface precipitation at 24 h, super-droplets (mm) |
| `qc_sdm` | profile | ensemble | cloud water over 72000-86400 s, super-droplets (g kg$^{-1}$) |
| `qr_sdm` | profile | ensemble | rain water over 72000-86400 s, super-droplets (g kg$^{-1}$) |
| `lwp_bulk` | series | ensemble | cloud water path, Kessler (g m$^{-2}$) |
| `rwp_bulk` | series | ensemble | rain water path, Kessler (g m$^{-2}$) |
| `cloud_cover_bulk` | series | ensemble | cloud cover, Kessler |
| `cloud_top_bulk` | series | ensemble | cloud top, Kessler (m) |
| `precip_bulk` | scalar | ensemble | surface precipitation at 24 h, Kessler (mm) |
| `qc_bulk` | profile | ensemble | cloud water over 72000-86400 s, Kessler (g kg$^{-1}$) |
| `qr_bulk` | profile | ensemble | rain water over 72000-86400 s, Kessler (g kg$^{-1}$) |

- Water paths are the column integrals of the horizontal-mean density times the mean mixing ratio
  (data log `mean`, every 60 s).
- Cloud cover and cloud top come from the plotfiles; a cell is cloudy above 1e-5 kg kg$^{-1}$ of
  cloud water.
- Profiles are means over 72000-86400 s. Surface precipitation is the domain mean of the accumulated
  rain in the last plotfile.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

Test members on Tuolumne at ERF 5a8145e3:

- The super-droplet runs form a field of shallow cumulus: cloud water path about 20 g m$^{-2}$, cloud
  cover 0.15-0.2, cloud top 2.5-2.9 km and 0.8 mm of surface precipitation in 24 h.
- The Kessler control forms an overcast layer under the top of the domain within 3 h: cloud cover 1.0
  from about 5000 s, cloud top 3.8 km (domain top 4 km), a cloud water path that rises to about
  800 g m$^{-2}$, and 20 mm of surface precipitation in 24 h.
- Neither the time step nor the damping causes this. Runs of 3 h with a time step of 0.3 s (as in
  ERF's `Exec/CanonicalTests/RICO/inputs_Kessler`) or without the damping reach 430-460 g m$^{-2}$
  and a cloud top above 3.6 km, as the control does. The control therefore checks that the bulk
  path reproduces itself; it is not a physical reference for this case.

```{include} figures/rico3D.md
```

## Members and cost

- Stochastic: 25 baseline members, 3 test members, 6 rerun members.
- Each point of a member runs as its own job, all at once, and a reduce job (walltime 1 h) reduces
  the member after its points.
- Four nodes per job on Matrix and Tuolumne, walltime 12 h, boxes of 32 x 32 x 100 cells. The case has
  no Dane entry.
- Time per step, from smoke runs of 20 steps (inclusive `ERF::Evolve()` time over 20; "-": not
  measured):

| Point | Dane (s per step) | Matrix (s per step) | Tuolumne (s per step) |
|---|---|---|---|
| `sdm` | - | - | 0.17 |
| `bulk` | - | - | 0.046 |

- Run time of a whole point, mean of the three test members on Tuolumne (86400 steps):

| Point | Run time (h) | Time per step (s) |
|---|---|---|
| `sdm` | 3.38 | 0.141 |
| `bulk` | 1.04 | 0.043 |

- The workflow projects the run time of each point from its smoke run (twice the measured time per
  step times the steps of the run) and stops a case before its runs when the projection exceeds
  what its jobs allow ([cycle](../cycle.md)).

## References

- van Zanten, M. C. et al. (2011). Controls on precipitation and cloudiness in simulations of
  trade-wind cumulus as observed during RICO. J. Adv. Model. Earth Syst. 3, M06001.
  <https://doi.org/10.1029/2011MS000056>
