# Layer 2: process cases

0D and 1D cases, one per microphysical process. A deterministic process is compared with an
analytic solution or laboratory data (`reference` tests); a stochastic one with the baseline
ensemble of the machine (`ensemble` tests), using many independent cells per run.

| Entry | Contents |
|---|---|
| `coalescenceGolovin/` | Golovin-kernel coalescence against the analytic solution |
| `coalescenceHall/` | Hall-kernel coalescence against the baseline ensemble |
| `coalescenceLong/` | Long-kernel coalescence against the baseline ensemble |
| `meltingBox/` | gradual melting against the melt-rate equation |
| `ventilationFactor/` | ventilation factor of evaporating drops against its fit formula |
| `freezingBox/` | immersion freezing against the INAS curve |
| `sublimationShaft/` | sublimation of falling ice spheres against the diffusion equation |
| `freezingShaft/` | immersion freezing of droplets rising through a cooling column against the INAS curve |
| `rimingShaft/` | riming of ice spheres falling through supercooled droplets against continuous collection |
| `sineMassFlux/` | 1D kinematic warm-rain column against the baseline ensemble |
| `iceAggregationBox/` | ice aggregation in a well-mixed box, fast and slow regimes, against the baseline ensemble |
| `meltingLayer/` | snowflakes melting in a warming layer against the melt-rate equation |
| `iceShaft/` | deposition, aggregation and riming of ice falling through a 1D column against the baseline ensemble |
