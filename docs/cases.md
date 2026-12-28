# Cases

| Layer | Case | Processes | Compared with |
|---|---|---|---|
| 1 | `sdmRegression` | all SDM processes in the ERF test suite | gold files of each machine |
| 2 | `coalescenceGolovin` | coalescence (Golovin kernel) | Golovin (1963) analytic solution; baseline ensemble |
| 2 | `coalescenceHall` | coalescence (Hall kernel), fall speed | baseline ensemble |
| 2 | `coalescenceLong` | coalescence (Long kernel), fall speed | baseline ensemble |
| 2 | `meltingBox` | melting | melt-rate equation (Seifert and Beheng 2006) |
| 2 | `meltingLayer` | melting, sedimentation | melt-rate equation with ERF's fall speeds, sweep of 6 configurations |
| 2 | `ventilationFactor` | condensation, ventilation | ventilation fit formula, sweep of 7 radii with and without ventilation |
| 2 | `freezingBox` | freezing | INAS curve (Niemand et al. 2012), sweep of 10 temperatures |
| 2 | `iceAggregationBox` | aggregation, fall speed | baseline ensemble; conserved ice mass |
| 2 | `iceShaft` | deposition, sublimation, aggregation, riming, sedimentation | baseline ensemble (Brdar and Seifert 2018 column) |
| 2 | `freezingShaft` | freezing | INAS curve (Niemand et al. 2012) along a rising column |
| 2 | `rimingShaft` | riming, sedimentation | continuous-collection equation with ERF's kernel and rime density, sweep of 3 water contents |
| 2 | `sineMassFlux` | condensation, evaporation, coalescence, sedimentation | baseline ensemble (Shipway and Hill 2012 KiD column) |
| 2 | `sublimationShaft` | deposition, sublimation, sedimentation | diffusion equation of a falling sphere, sweep of 3 humidities |

GPU builds of ERF leave out the collision tests of the test suite, so on GPUs coalescence,
aggregation and riming are verified by the layer-2 cases only.
