# Cases

| Layer | Case | Processes | Compared with |
|---|---|---|---|
| 1 | `sdmRegression` | all SDM processes in the ERF test suite | gold files of each machine |
| 2 | `coalescenceGolovin` | coalescence (Golovin kernel) | Golovin (1963) analytic solution; baseline ensemble |

GPU builds of ERF leave out the collision tests of the test suite, so on GPUs coalescence,
aggregation and riming are verified by the layer-2 cases only.
