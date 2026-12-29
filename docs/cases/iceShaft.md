# Several ice processes: ice shaft

Case `iceShaft` (`cases/layer2/iceShaft`).

Ice injected at the top of a 5 km column falls through a prescribed frozen environment until its
profiles are steady. Four sweep points add processes in turn, as in Fig. 7 of Brdar and Seifert
(2018): sedimentation (S), with deposition and sublimation (SD), and with aggregation at collection
efficiencies of 0.1 and 1.0 (SDA). The case verifies these processes together against the baseline
ensemble.

## Physics

- Vapour deposition and sublimation of an ice particle follow

  $$
  \frac{dm}{dt} = \frac{4 \pi C f_v (S_i - 1)}{F_k + F_d},
  $$

  with the capacitance $C$ of the spheroid, the saturation ratio over ice $S_i$, the ventilation
  factor $f_v$, and the heat and vapour diffusion terms $F_k$ and $F_d$.
- Aggregation of ice pairs uses the kernel
  $E_{\mathrm{agg}} (\sqrt{A_i} + \sqrt{A_j})^2 |v_i - v_j|$, with $E_{\mathrm{agg}}$ = 0.1 or 1.0.
- Sedimentation: each super-droplet falls with its terminal velocity.
- Reference: none, the baseline ensemble. Brdar and Seifert (2018) show the same profiles from
  McSnow; the figures below follow their Fig. 7.

## Set-up

| Quantity | Value |
|---|---|
| domain | 80 m x 80 m x 5000 m, periodic in x and y, slip walls at bottom and top |
| grid | 4 x 4 x 250 cells (dz = 20 m) |
| mode | kinematic: the super-droplets do not change the flow state |
| collision box | 4 x 4 x 1 cells, one box per level |
| injected ice | top level (4980 to 5000 m), 1000 m$^{-3}$ s$^{-1}$, 4 super-droplets per second |
| injected masses | exponential, mean 1e-9 kg, minimum 3.8e-11 kg, apparent density 100 kg m$^{-3}$ |
| output | plotfiles every 3000 s with the super-droplet attributes |

Sweep points:

| Point | Processes | Aggregation efficiency | Time step (s) | Duration (s) | Steady window (s) |
|---|---|---|---|---|---|
| `S` | sedimentation | - | 5 | 180000 | 174000-180000 |
| `SD` | + deposition and sublimation | - | 1 | 39000 | 33000-39000 |
| `SDA01` | + aggregation | 0.1 | 1 | 54000 | 48000-54000 |
| `SDA10` | + aggregation | 1.0 | 1 | 69000 | 63000-69000 |

- The environment (`input_sounding`, written by `makeSoundings.py`) has a temperature of 273.15 K
  at the surface with a lapse rate of 6.2 K km$^{-1}$, a surface pressure of 1000 hPa, 2 %
  supersaturation over ice above 2 km, saturation over water from 1 to 2 km, and a relative
  humidity over water that falls downward from 100 % by 0.05 % per m below 1 km.
- `S` has no growth, so the time step changes only its top level, which the injected ice leaves
  partly within its first step (about 6 % fewer particles there at 5 s than at 1 s for a fall speed
  of 0.5 m s$^{-1}$). The step of 5 s cuts the cost of its long spin-up (the slowest ice takes about
  50 h to settle).
- The physical injection rate is that of Brdar and Seifert (2018); the number of super-droplets
  injected per second sets the noise and the super-droplet count, not the expected profiles.

## Metrics

| Metric | Kind | Test | Quantity |
|---|---|---|---|
| `Ni_{point}` | profile | ensemble | ice number density (m$^{-3}$) |
| `Mi_{point}` | profile | ensemble | ice mass density (kg m$^{-3}$) |
| `FN_{point}` | profile | ensemble | downward ice number flux (m$^{-2}$ s$^{-1}$) |
| `FM_{point}` | profile | ensemble | downward ice mass flux (kg m$^{-2}$ s$^{-1}$) |
| `mean_monomers` | profile | ensemble | monomers per ice particle, `SDA10` |
| `mass_spectrum_2250` | spectrum | ensemble | $dN/d\log_{10} m$ at 2000-2500 m, `SDA10` (m$^{-3}$) |
| `mass_spectrum_1250` | spectrum | ensemble | $dN/d\log_{10} m$ at 1000-1500 m, `SDA10` (m$^{-3}$) |

- `{point}` is each of `S`, `SD`, `SDA01` and `SDA10`: 16 profile metrics.
- The profiles sum the live super-droplets (ice mass above 3.9e-23 kg) of each 20 m level and
  average three plotfiles, 3000 s apart, over the steady window of the point.
- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).

## Figures

```{include} figures/iceShaft.md
```

## Members and cost

- Stochastic: 10 baseline members, 3 test members, 6 rerun members, 1 member per job.
- One node and one rank per job; walltime limits 16 h on Dane, 5 h on Matrix and Tuolumne.
- A member runs 198000 steps over the four points. The shorter version of the case (18000 steps,
  4 super-droplets per second) took 55 min on Dane and 12 min on Matrix.

## Notes

- The super-droplet count per level (figure `Ns`) is lower than in Brdar and Seifert (2018) by the
  ratio of the injected super-droplet numbers; the other profiles compare directly.

## References

- Brdar, S. and Seifert, A. (2018). McSnow: a Monte-Carlo particle model for riming and
  aggregation of ice particles in a multidimensional microphysical phase space. J. Adv. Model.
  Earth Syst. 10, 187-206. <https://doi.org/10.1002/2017MS001167>
