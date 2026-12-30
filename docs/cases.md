# Cases

One page per case describes its physics, set-up, metrics, members and cost, with the figures
of its members. The figures show the ensembles of the machines, not a test against them.

| Group | Layer | Case | Processes | Compared with |
|---|---|---|---|---|
| [ERF test suite](cases/regressionTests.md) | 1 | [`sdmRegression`](cases/sdmRegression.md) | all SDM processes in the ERF test suite | gold files of each machine; laboratory data for deposition and fall speed |
| [Coalescence](cases/coalescence.md) | 2 | [`coalescenceGolovin`](cases/coalescenceGolovin.md) | coalescence (Golovin kernel) | Golovin (1963) analytic solution; baseline ensemble |
| [Coalescence](cases/coalescence.md) | 2 | [`coalescenceHall`](cases/coalescenceHall.md) | coalescence (Hall kernel), fall speed | baseline ensemble |
| [Coalescence](cases/coalescence.md) | 2 | [`coalescenceLong`](cases/coalescenceLong.md) | coalescence (Long kernel), fall speed | baseline ensemble |
| [Condensation and evaporation](cases/condensation.md) | 2 | [`ventilationFactor`](cases/ventilationFactor.md) | condensation, ventilation | ventilation fit formula, sweep of 7 radii with and without ventilation |
| [Condensation and evaporation](cases/condensation.md) | 2 | [`sineMassFlux`](cases/sineMassFlux.md) | condensation, evaporation, coalescence, sedimentation | baseline ensemble (Shipway and Hill 2012 KiD column) |
| [Freezing](cases/freezing.md) | 2 | [`freezingShaft`](cases/freezingShaft.md) | freezing | INAS curve (Niemand et al. 2012) along a rising column |
| [Melting](cases/melting.md) | 2 | [`meltingBox`](cases/meltingBox.md) | melting | melt-rate equation (Seifert and Beheng 2006) |
| [Melting](cases/melting.md) | 2 | [`meltingLayer`](cases/meltingLayer.md) | melting, sedimentation | melt-rate equation with ERF's fall speeds, sweep of 6 configurations |
| [Deposition and sublimation](cases/depositionSublimation.md) | 2 | [`sublimationShaft`](cases/sublimationShaft.md) | deposition, sublimation, sedimentation | diffusion equation of a falling sphere, sweep of 3 humidities |
| [Riming](cases/riming.md) | 2 | [`rimingShaft`](cases/rimingShaft.md) | riming, sedimentation | continuous-collection equation with ERF's kernel and rime density, sweep of 3 water contents |
| [Aggregation](cases/aggregation.md) | 2 | [`iceAggregationBox`](cases/iceAggregationBox.md) | aggregation, fall speed | baseline ensemble; conserved ice mass |
| [Several ice processes](cases/iceProcesses.md) | 2 | [`iceShaft`](cases/iceShaft.md) | deposition, sublimation, aggregation, sedimentation | baseline ensemble (Brdar and Seifert 2018 column, Fig. 7) |
| [Stratocumulus](cases/stratocumulus.md) | 3 | [`dycomsRF01`](cases/dycomsRF01.md) | condensation, evaporation, coalescence, sedimentation, radiative cooling | baseline ensemble; bulk-microphysics control (Kessler) |
| [Shallow cumulus](cases/shallowCumulus.md) | 3 | [`rico3D`](cases/rico3D.md) | condensation, evaporation, coalescence, sedimentation | baseline ensemble; bulk-microphysics control (Kessler) |
| [Cumulus congestus](cases/congestus.md) | 3 | [`congestus3D`](cases/congestus3D.md) | condensation, evaporation, coalescence, sedimentation | baseline ensemble; bulk-microphysics control (Kessler) |
| [Cumulus congestus](cases/congestus.md) | 3 | [`congestusCold2D`](cases/congestusCold2D.md) | condensation, evaporation, coalescence, sedimentation, freezing, deposition, sublimation, riming, aggregation, melting | baseline ensemble; bulk-microphysics control (Morrison) |
| [Cumulus congestus](cases/congestus.md) | 3 | [`congestusCold3D`](cases/congestusCold3D.md) | condensation, evaporation, coalescence, sedimentation, freezing, deposition, sublimation, riming, aggregation, melting | baseline ensemble; bulk-microphysics control (Morrison) |
| [Deep convection](cases/deepConvection.md) | 3 | [`gateDeepReduced`](cases/gateDeepReduced.md) | condensation, evaporation, coalescence, sedimentation, freezing, deposition, sublimation, riming, aggregation, melting | baseline ensemble; bulk-microphysics control (Morrison) |

The layer-3 cases without a `dane` entry in `resources` (`rico3D`, `congestusCold3D` and
`gateDeepReduced`) run on Matrix and Tuolumne only.

GPU builds of ERF leave out the collision tests of the test suite, so on GPUs coalescence,
aggregation and riming are verified by the layer-2 cases only.

```{toctree}
:hidden:

ERF test suite <cases/regressionTests>
Coalescence <cases/coalescence>
Condensation and evaporation <cases/condensation>
Freezing <cases/freezing>
Melting <cases/melting>
Deposition and sublimation <cases/depositionSublimation>
Riming <cases/riming>
Aggregation <cases/aggregation>
Several ice processes <cases/iceProcesses>
Stratocumulus <cases/stratocumulus>
Shallow cumulus <cases/shallowCumulus>
Cumulus congestus <cases/congestus>
Deep convection <cases/deepConvection>
```
