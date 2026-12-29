# Cell volume

The suite checks that initialization, recycling and per-cell and per-box injection use the physical cell volume on a stretched mesh. It also covers zero number density and the super-droplet counts.

Suites: `SDMCellVolume`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`SDMCellVolume.CountsFollowCreatedSuperDroplets <unit-sdmcellvolume-countsfollowcreatedsuperdroplets>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMCellVolume.DensityModeOfInitializationAndInjection <unit-sdmcellvolume-densitymodeofinitializationandinjection>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMCellVolume.InitializationFollowsPhysicalCellVolume <unit-sdmcellvolume-initializationfollowsphysicalcellvolume>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMCellVolume.PerBoxInjectionFollowsPhysicalCellVolume <unit-sdmcellvolume-perboxinjectionfollowsphysicalcellvolume>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMCellVolume.PerCellInjectionFollowsPhysicalCellVolume <unit-sdmcellvolume-percellinjectionfollowsphysicalcellvolume>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMCellVolume.RecyclingUsesMeanPhysicalCellVolume <unit-sdmcellvolume-recyclingusesmeanphysicalcellvolume>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMCellVolume.ZeroDensityAddsNothing <unit-sdmcellvolume-zerodensityaddsnothing>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-sdmcellvolume-countsfollowcreatedsuperdroplets)=
### `SDMCellVolume.CountsFollowCreatedSuperDroplets`

An initialization without particles must create no super-droplets, and no super-droplet may get a zero multiplicity where a cell has fewer particles than super-droplets.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp#L348).

(unit-sdmcellvolume-densitymodeofinitializationandinjection)=
### `SDMCellVolume.DensityModeOfInitializationAndInjection`

A cell's super-droplet count comes from a super-droplet density, or from the per-cell count when none is set: an initialization without a density has -1, an injection without a rate 0.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp#L379).

(unit-sdmcellvolume-initializationfollowsphysicalcellvolume)=
### `SDMCellVolume.InitializationFollowsPhysicalCellVolume`

On a stretched mesh the initial super-droplets and the multiplicity of super-droplets entering through an open boundary must follow each cell's physical volume; with the computational volume the thin layers hold twice and the thick layers two thirds of the specified number density.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp#L333).

(unit-sdmcellvolume-perboxinjectionfollowsphysicalcellvolume)=
### `SDMCellVolume.PerBoxInjectionFollowsPhysicalCellVolume`

Per-box injection must bin its scattered super-droplets by physical height, so each layer receives a share in proportion to its physical volume.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp#L372).

(unit-sdmcellvolume-percellinjectionfollowsphysicalcellvolume)=
### `SDMCellVolume.PerCellInjectionFollowsPhysicalCellVolume`

Per-cell injection must deliver the specified number per unit physical volume in thin and thick cells alike, including steps that add less than one particle per super-droplet and a time step that changes the number of super-droplets per cell.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp#L365).

(unit-sdmcellvolume-recyclingusesmeanphysicalcellvolume)=
### `SDMCellVolume.RecyclingUsesMeanPhysicalCellVolume`

Recycled super-droplets are placed uniformly in physical space, so they must all take one multiplicity, that of the mean physical cell volume; per-cell multiplicities would make the number density follow the cell volume, and the computational volume overstates it where the columns are shorter than the computational height.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp#L357).

(unit-sdmcellvolume-zerodensityaddsnothing)=
### `SDMCellVolume.ZeroDensityAddsNothing`

A zero number density must add no super-droplets on a stretched mesh, as on a uniform one, whatever the number of super-droplets per cell.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestCellVolume.cpp#L340).

