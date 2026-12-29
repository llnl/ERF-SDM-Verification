# Condensation and evaporation: kinematic column

Case `sineMassFlux` (`cases/layer2/sineMassFlux`).

One-dimensional kinematic warm-rain column. It verifies condensation and evaporation, and then
coalescence and sedimentation, under a prescribed updraught, against the baseline ensemble.

## Physics

- A prescribed mass flux lifts moist air for 600 s,

  $$
  \rho w = \begin{cases} 2 \sin(\pi t / 600)\ \mathrm{kg\,m^{-2}\,s^{-1}}, & t < 600\ \mathrm{s}, \\
  0, & t \ge 600\ \mathrm{s}. \end{cases}
  $$

  The super-droplets move with the same velocity $w$; in the point with sedimentation they also
  fall with their terminal velocity.
- Each super-droplet grows or evaporates by

  $$
  R \frac{dR}{dt} = f_v\, \frac{(S - 1) - \dfrac{a}{T R} + \dfrac{b N_s}{R^3}}{F_k + F_d},
  $$

  with saturation ratio $S$, temperature $T$, curvature term $a$, solute term $b N_s$, the heat
  and vapour diffusion terms $F_k$ and $F_d$, and the ventilation factor $f_v$
  (`mass_change_ventilation = true`).
- Coalescence uses the Hall kernel in boxes of one cell.
- Reference: none, the baseline ensemble. The column follows the kinematic driver of Shipway and
  Hill (2012).

## Set-up

| Quantity | Value |
|---|---|
| domain | 400 m x 400 m x 2975 m, periodic in x and y, outflow at bottom and top |
| grid | 4 x 4 x 50 cells (dz = 59.5 m) |
| time step | 0.25 s |
| super-droplets | 128 per cell |
| aerosol | ammonium sulfate, 5e7 m$^{-3}$ scaled with air density |
| aerosol radius | log-normal, mean 80 nm, standard deviation of $\ln R$ 0.146, from 1 nm to 5 um |
| rain threshold | radius 40 um (ERF default): smaller drops are cloud water, larger ones rain |
| turbulence | Smagorinsky, $C_s$ = 0.17 |
| processes | warm only (`include_cold_processes = false`) |

The initial column is `input_sounding` (surface pressure 1015 hPa):

| Height (m) | Potential temperature (K) | Vapour (g kg$^{-1}$) |
|---|---|---|
| 0 | 297.9 | 16.0 |
| 740 | 297.9 | 13.8 |
| 3260 | 312.66 | 2.4 |

Sweep points:

| Point | Coalescence | Sedimentation | Nudging of theta | Duration (s) |
|---|---|---|---|---|
| `cond` | no | no | yes | 1200 |
| `coal` | yes | yes | no | 3600 |

- `coal` has no theta nudging, so that the cloud is deep enough to rain.

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `cwp_cond` | series | ensemble | - | cloud water path, `cond` (mm) |
| `qc_cond_600` | profile | ensemble | - | cloud water at 600 s, `cond` (g kg$^{-1}$) |
| `radius_cond_600` | profile | ensemble | - | mean super-droplet radius at 600 s, `cond` (um) |
| `cwp_coal` | series | ensemble | - | cloud water path, `coal` (mm) |
| `rwp_coal` | series | ensemble | - | rain water path, `coal` (mm) |
| `qc_coal_600` | profile | ensemble | - | cloud water at 600 s, `coal` (g kg$^{-1}$) |
| `qr_coal_mean` | profile | ensemble | - | time-mean rain water, `coal` (g kg$^{-1}$) |
| `number_coal_1200` | profile | ensemble | - | droplet number at 1200 s, `coal` (cm$^{-3}$) |
| `precip_coal` | scalar | ensemble | - | surface precipitation at 3600 s, `coal` (mm) |

- Profiles are horizontal means; water paths are column integrals of density times mixing ratio.
  Outputs are every 60 s.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

```{include} figures/sineMassFlux.md
```

## Members and cost

- Stochastic: 50 baseline members, 5 test members, 10 rerun members, 1 member per job; each
  member runs both points.
- One node and one rank per job; walltime limit 2 h on Dane and 30 min on Matrix and Tuolumne.
- Each member advances 102400 super-droplets (128 per cell, 800 cells) over 4800 steps (`cond`) and
  14400 steps (`coal`). No measured timings are recorded in the case; the job limit bounds a member.

## Notes

- The mass flux forces the flow through a custom vertical subsidence term
  (`erf.add_custom_w_subsidence`).
- Nudging acts on potential temperature and on the zero winds of the sounding, not on vapour.
- The domain top (2975 m) is below the top of the sounding (3260 m).

## References

- Shipway, B. J. and Hill, A. A. (2012). Diagnosis of systematic differences between multiple
  parametrizations of warm rain microphysics using a kinematic framework. Q. J. R. Meteorol. Soc.
  138, 2196-2211. <https://doi.org/10.1002/qj.1913>
- Shima, S. et al. (2009). The super-droplet method for the numerical simulation of clouds and
  precipitation. Q. J. R. Meteorol. Soc. 135, 1307-1320. <https://doi.org/10.1002/qj.441>
- Hall, W. D. (1980). A detailed microphysical model within a two-dimensional dynamic framework:
  model description and preliminary results. J. Atmos. Sci. 37, 2486-2507.
  <https://doi.org/10.1175/1520-0469(1980)037%3C2486:ADMMWA%3E2.0.CO;2>
