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
| time step | 1 s |
| injected ice | top level (4980 to 5000 m), 1000 m$^{-3}$ s$^{-1}$, 8 super-droplets per cell and step (128 per second) |
| injected masses | exponential, mean 1e-9 kg, minimum 3.8e-11 kg, apparent density 100 kg m$^{-3}$ |
| output | plotfiles every 3000 s with the super-droplet attributes |

Sweep points:

| Point | Processes | Aggregation efficiency | Duration (s) | Steady window (s) |
|---|---|---|---|---|
| `S` | sedimentation | - | 180000 | 174000-180000 |
| `SD` | + deposition and sublimation | - | 39000 | 33000-39000 |
| `SDA01` | + aggregation | 0.1 | 54000 | 48000-54000 |
| `SDA10` | + aggregation | 1.0 | 69000 | 63000-69000 |

- The environment (`input_sounding`, written by `makeSoundings.py`) has a temperature of 273.15 K
  at the surface with a lapse rate of 6.2 K km$^{-1}$, a surface pressure of 1000 hPa, 2 %
  supersaturation over ice above 2 km, saturation over water from 1 to 2 km, and a relative
  humidity over water that falls downward from 100 % by 0.05 % per m below 1 km.
- `S` needs the longest spin-up: its slowest ice takes about 50 h to settle.
- Each point stops at the end of its window; the profiles in the window do not depend on a later
  stop time.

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

- Stochastic: 8 baseline members, 3 test members, 4 rerun members.
- Each point of a member runs as its own job, all at once, and a one-node job reduces the member
  after its points. A point that may outlast one job runs as a chain of jobs that restart from
  checkpoints written every 3000 steps: two jobs for each aggregation point on Matrix and
  Tuolumne; on Dane two for `S` and `SD`, three for `SDA01` and four for `SDA10`.
- One node per job: 32 ranks per run on Dane (boxes of 4 x 4 x 8 cells), one GPU per run on Matrix
  and Tuolumne. One job runs the same point of up to three members on Dane (96 of the 112 cores) and
  of up to four on Matrix (one per GPU).
- With ERF 5a8145e3, aggregation in this case weakens with the number of MPI ranks: at 3000 s of
  `SDA10` the mean number of monomers per crystal is 1.48 on one rank (Dane, Matrix and Tuolumne
  alike), 1.22 on two ranks and 1.03 on 32 ranks. With one coalescence bin per cell instead of one
  per level, one and two ranks agree (1.48). The Dane runs on 32 ranks therefore disagree with the
  GPU runs in `SDA01` and `SDA10`, and the case has no Dane baseline.
- Walltime per job: 24 h on Dane; 5, 2.5, 16 and 20 h on Matrix and 6, 3, 18 and 22 h on Tuolumne
  for `S`, `SD`, `SDA01` and `SDA10`.
- On Dane the first 3000 steps of `S` took 393, 290, 234 and 221 s with 4, 8, 16 and 32 ranks, and
  those of `SDA10` 334 and 318 s with 16 and 32 ranks; early in the run the ice fills only the top of
  the column, so most boxes are idle.
- Three `SDA10` runs side by side on one Dane node took 442 s for the first 3000 steps (318 s for one
  run alone): three members per node cost about half the node-hours of one member per node.
- A member runs 342000 steps over the four points. Run to 180000 s, the points took about 3.5 h
  (`S`), 1.3 h (`SD`) and 12 h (each aggregation point) on one Matrix GPU, and over 10 h (`S`) and
  about 22 h (each aggregation point) on one Tuolumne GPU.

## References

- Brdar, S. and Seifert, A. (2018). McSnow: a Monte-Carlo particle model for riming and
  aggregation of ice particles in a multidimensional microphysical phase space. J. Adv. Model.
  Earth Syst. 10, 187-206. <https://doi.org/10.1002/2017MS001167>
