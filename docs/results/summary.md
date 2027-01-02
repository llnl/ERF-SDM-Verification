## Latest cycle

- Cycle: `20261228-5a8145e3-2` (test)
- ERF commit: `5a8145e3f82c` (5a8145e3f82c7cd00111ba89fc6949077e6d5ed5)
- Started: 2026-12-28T15:49:41-0800; this page written: 2027-01-02T02:15:01-0800

| Step | dane | matrix | tuolumne |
|---|---|---|---|
| Build | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| SDM regression tests | <span class="sdmv-red">fail</span> | <span class="sdmv-red">fail</span> | <span class="sdmv-red">fail</span> |
| Smoke run: congestus3D | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| Smoke run: congestusCold2D | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| Smoke run: congestusCold3D | - | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| Smoke run: dycomsRF01 | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| Smoke run: gateDeepReduced | - | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| Smoke run: rico3D | - | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [coalescenceGolovin](results/coalescenceGolovin.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [coalescenceHall](results/coalescenceHall.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [coalescenceLong](results/coalescenceLong.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [freezingShaft](results/freezingShaft.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [iceAggregationBox](results/iceAggregationBox.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [iceShaft](results/iceShaft.md) (layer 2) | <span class="sdmv-grey">no baseline</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-grey">no baseline</span> |
| [meltingBox](results/meltingBox.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [meltingLayer](results/meltingLayer.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [rimingShaft](results/rimingShaft.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [sineMassFlux](results/sineMassFlux.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [sublimationShaft](results/sublimationShaft.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [ventilationFactor](results/ventilationFactor.md) (layer 2) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [congestus3D](results/congestus3D.md) (layer 3) | pending | <span class="sdmv-grey">no baseline</span> | <span class="sdmv-green">pass</span> |
| [congestusCold2D](results/congestusCold2D.md) (layer 3) | <span class="sdmv-grey">no baseline</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [congestusCold3D](results/congestusCold3D.md) (layer 3) | - | pending | <span class="sdmv-grey">no baseline</span> |
| [dycomsRF01](results/dycomsRF01.md) (layer 3) | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| [gateDeepReduced](results/gateDeepReduced.md) (layer 3) | - | <span class="sdmv-red">run failed</span> | <span class="sdmv-red">run failed</span> |
| [rico3D](results/rico3D.md) (layer 3) | - | <span class="sdmv-red">run failed</span> | <span class="sdmv-green">pass</span> |

Steps that did not pass:

- dane, `layer1`: 1 unit test(s) failed: SpeciesProjection.DiagnosticRefreshMatchesNormalDimensionsAndGhostRepresentation
- matrix, `layer1`: 1 unit test(s) failed: SpeciesProjection.DiagnosticRefreshMatchesNormalDimensionsAndGhostRepresentation
- matrix, `run/gateDeepReduced`: m000: 906849: amrex::Abort::6::CUDA error 700 in file AMReX_GpuDevice.cpp line 188: an illegal memory access was encountered
- matrix, `run/rico3D`: m000: 40002: amrex::Abort::3::CUDA error 700 in file AMReX_GpuDevice.cpp line 188: an illegal memory access was encountered; m001: 14213: amrex::Abort::3::CUDA error 700 in file AMReX_GpuDevice.cpp line 188: an illegal memory access was encountered; m002: incomplete; job(s) 592348 did not complete
- tuolumne, `layer1`: 1 unit test(s) failed: SpeciesProjection.DiagnosticRefreshMatchesNormalDimensionsAndGhostRepresentation
- tuolumne, `run/gateDeepReduced`: m000: 3012662: ERF: exit() was called while AMReX was still initialised, so the run stopped before finishing; the reason should be printed above (a Fortran STOP in a coupled library such as Noah-MP, an error exit in

```{toctree}
:hidden:
:caption: Results

Latest cycle <self>
results/coalescenceGolovin
results/coalescenceHall
results/coalescenceLong
results/freezingShaft
results/iceAggregationBox
results/iceShaft
results/meltingBox
results/meltingLayer
results/rimingShaft
results/sineMassFlux
results/sublimationShaft
results/ventilationFactor
results/congestus3D
results/congestusCold2D
results/congestusCold3D
results/dycomsRF01
results/gateDeepReduced
results/rico3D
```
