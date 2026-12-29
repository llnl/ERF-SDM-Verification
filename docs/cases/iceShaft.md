# Several ice processes: ice shaft

Case `iceShaft` (`cases/layer2/iceShaft`).

Ice falling through a one-dimensional column with a supercooled droplet layer. It verifies
deposition, sublimation, aggregation, riming and sedimentation together, against the baseline
ensemble.

## Physics

- Vapour deposition and sublimation of an ice particle follow

  $$
  \frac{dm}{dt} = \frac{4 \pi C f_v (S_i - 1)}{F_k + F_d},
  $$

  with the capacitance $C$ of the spheroid, the saturation ratio over ice $S_i$, the ventilation
  factor $f_v$, and the heat and vapour diffusion terms $F_k$ and $F_d$.
- Aggregation of ice pairs uses the kernel
  $E_{\mathrm{agg}} (\sqrt{A_i} + \sqrt{A_j})^2 |v_i - v_j|$ with $E_{\mathrm{agg}}$ = 1.
- Riming: ice particles collect cloud droplets with ERF's collision-riming efficiencies.
- Sedimentation: each super-droplet falls with its terminal velocity.
- Reference: none, the baseline ensemble. The case follows the column of Brdar and Seifert (2018),
  Sec. 2.4.2.

## Set-up

| Quantity | Value |
|---|---|
| domain | 80 m x 80 m x 5000 m, periodic in x and y, slip walls at bottom and top |
| grid | 4 x 4 x 250 cells (dz = 20 m) |
| time step | 1 s |
| duration | 18000 s |
| mode | kinematic: the super-droplets do not change the flow state |
| collision box | 4 x 4 x 1 cells, one box per level |

The environment (`input_sounding`, written by `makeSoundings.py`) has a temperature of 273.15 K at
the surface with a lapse rate of 6.2 K km$^{-1}$, a surface pressure of 1000 hPa and three zones of
humidity:

| Height (km) | Humidity |
|---|---|
| above 2 | 2 % supersaturated over ice |
| 1 to 2 | saturated over water |
| below 1 | relative humidity over water falls downward from 100 % by 0.05 % per m |

Super-droplets:

| Population | Where | Number | Mass | Super-droplets |
|---|---|---|---|---|
| cloud droplets (set once) | 1 to 2 km | 7.2e7 m$^{-3}$ (0.3 g m$^{-3}$) | 4.19e-12 kg (diameter 20 um) | 8 per cell |
| ice (injected) | 4980 to 5000 m | rate of 1000 m$^{-3}$ s$^{-1}$ | exponential, mean 1e-9 kg, minimum 3.8e-11 kg | 4 per second |

- The injected ice has an apparent density of 100 kg m$^{-3}$; all particles carry NaCl (1e-19 kg).

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `ice_mass_density` | profile | ensemble | - | ice mass density, 12000-18000 s (kg m$^{-3}$) |
| `ice_number_density` | profile | ensemble | - | ice number density, 12000-18000 s (m$^{-3}$) |
| `mean_monomers` | profile | ensemble | - | monomers per ice particle, 12000-18000 s |
| `ice_mass_flux` | profile | ensemble | - | downward ice mass flux, 12000-18000 s (kg m$^{-2}$ s$^{-1}$) |
| `mass_spectrum_2250` | spectrum | ensemble | - | $dN/d\log_{10} m$ at 2000-2500 m, 12000-18000 s (m$^{-3}$) |
| `mass_spectrum_1250` | spectrum | ensemble | - | $dN/d\log_{10} m$ at 1000-1500 m, 12000-18000 s (m$^{-3}$) |
| `rime_mass_density` | profile | ensemble | - | rime mass density, 6000-12000 s (kg m$^{-3}$) |
| `liquid_water_path` | series | ensemble | - | liquid water path of the droplets (kg m$^{-2}$) |

- The metrics come from the super-droplet attributes in the plotfiles, every 1000 s.
- Ice profiles use height bins of 100 m from 500 to 5000 m; the ice has sublimated below 300 m.
  The rime profile covers 500 to 2000 m.
- The ice profiles and spectra are means over the quasi-steady window, the rime mass over the
  earlier window in which the ice collects the droplets.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

```{include} figures/iceShaft.md
```

## Members and cost

- Stochastic: 20 baseline members, 5 test members, 10 rerun members, 1 member per job.
- One node and one rank per job on Dane, Matrix and Tuolumne; walltime limit 1 h.
- Each member runs 18000 steps. No measured timings are recorded in the case; the job limit bounds
  a member.

## Notes

- Droplet-droplet collisions are on as well, with ERF's default `sedimentation` kernel.
- The droplets are set once, so the reservoir is not replenished.

## References

- Brdar, S. and Seifert, A. (2018). McSnow: a Monte-Carlo particle model for riming and
  aggregation of ice particles in a multidimensional microphysical phase space. J. Adv. Model.
  Earth Syst. 10, 187-206. <https://doi.org/10.1002/2017MS001167>
