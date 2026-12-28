# Cases

One page per case describes its physics, set-up, metrics, members and cost, with the figures
of its members. The figures show the ensembles of the machines, not a test against them.

| Layer | Case | Processes | Compared with |
|---|---|---|---|
| 1 | [`sdmRegression`](cases/sdmRegression.md) | all SDM processes in the ERF test suite | gold files of each machine |
| 2 | [`coalescenceGolovin`](cases/coalescenceGolovin.md) | coalescence (Golovin kernel) | Golovin (1963) analytic solution; baseline ensemble |
| 2 | [`coalescenceHall`](cases/coalescenceHall.md) | coalescence (Hall kernel), fall speed | baseline ensemble |
| 2 | [`coalescenceLong`](cases/coalescenceLong.md) | coalescence (Long kernel), fall speed | baseline ensemble |
| 2 | [`meltingBox`](cases/meltingBox.md) | melting | melt-rate equation (Seifert and Beheng 2006) |
| 2 | [`meltingLayer`](cases/meltingLayer.md) | melting, sedimentation | melt-rate equation with ERF's fall speeds, sweep of 6 configurations |
| 2 | [`ventilationFactor`](cases/ventilationFactor.md) | condensation, ventilation | ventilation fit formula, sweep of 7 radii with and without ventilation |
| 2 | [`freezingBox`](cases/freezingBox.md) | freezing | INAS curve (Niemand et al. 2012), sweep of 10 temperatures |
| 2 | [`iceAggregationBox`](cases/iceAggregationBox.md) | aggregation, fall speed | baseline ensemble; conserved ice mass |
| 2 | [`iceShaft`](cases/iceShaft.md) | deposition, sublimation, aggregation, riming, sedimentation | baseline ensemble (Brdar and Seifert 2018 column) |
| 2 | [`freezingShaft`](cases/freezingShaft.md) | freezing | INAS curve (Niemand et al. 2012) along a rising column |
| 2 | [`rimingShaft`](cases/rimingShaft.md) | riming, sedimentation | continuous-collection equation with ERF's kernel and rime density, sweep of 3 water contents |
| 2 | [`sineMassFlux`](cases/sineMassFlux.md) | condensation, evaporation, coalescence, sedimentation | baseline ensemble (Shipway and Hill 2012 KiD column) |
| 2 | [`sublimationShaft`](cases/sublimationShaft.md) | deposition, sublimation, sedimentation | diffusion equation of a falling sphere, sweep of 3 humidities |

GPU builds of ERF leave out the collision tests of the test suite, so on GPUs coalescence,
aggregation and riming are verified by the layer-2 cases only.

```{toctree}
:hidden:

cases/sdmRegression
cases/coalescenceGolovin
cases/coalescenceHall
cases/coalescenceLong
cases/meltingBox
cases/meltingLayer
cases/ventilationFactor
cases/freezingBox
cases/iceAggregationBox
cases/iceShaft
cases/freezingShaft
cases/rimingShaft
cases/sineMassFlux
cases/sublimationShaft
```
