# Species projection

The suite checks that particle-to-mesh deposition conserves particle mass at walls, periodic seams and level edges, and that composite initialization and density scaling act once on each level. It also checks conservative, deterministic repopulation of empty fine cells and the refresh of diagnostic fields.

Suites: `SpeciesProjection`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`SpeciesProjection.CICConservesParticleMassAtWalls <unit-speciesprojection-cicconservesparticlemassatwalls>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SpeciesProjection.CompositeCICConservesParticleMassAtWallsAndLevelEdges <unit-speciesprojection-compositecicconservesparticlemassatwallsandleveledges>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SpeciesProjection.CompositeInitializationScalesEachLevelOnce <unit-speciesprojection-compositeinitializationscaleseachlevelonce>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SpeciesProjection.DiagnosticRefreshMatchesNormalDimensionsAndGhostRepresentation <unit-speciesprojection-diagnosticrefreshmatchesnormaldimensionsandghostrepresentation>` | <span class="sdmv-red">fail</span> | <span class="sdmv-red">fail</span> | <span class="sdmv-red">fail</span> |
| {ref}`SpeciesProjection.LimitedDonorIsConservativeCompactAndDeterministic <unit-speciesprojection-limiteddonorisconservativecompactanddeterministic>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-speciesprojection-cicconservesparticlemassatwalls)=
### `SpeciesProjection.CICConservesParticleMassAtWalls`

the plain CIC deposit of water and ice must fold the share outside a non-periodic wall into the wall cell (#5174).

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp#L89).

(unit-speciesprojection-compositecicconservesparticlemassatwallsandleveledges)=
### `SpeciesProjection.CompositeCICConservesParticleMassAtWallsAndLevelEdges`

CIC weight outside physical walls or on covered coarse cells must not lose or duplicate represented particle mass. A unit-mass particle checks composite deposition on both sides of a level edge and across a periodic seam.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp#L81).

(unit-speciesprojection-compositeinitializationscaleseachlevelonce)=
### `SpeciesProjection.CompositeInitializationScalesEachLevelOnce`

Covered coarse cells must not seed a second initial population, and density scaling must use the flow on each owning level before particles move. Distinct level densities give an exact composite multiplicity oracle.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp#L154).

(unit-speciesprojection-diagnosticrefreshmatchesnormaldimensionsandghostrepresentation)=
### `SpeciesProjection.DiagnosticRefreshMatchesNormalDimensionsAndGhostRepresentation`

Redistribution-only refresh must preserve normal SDM projection semantics, including one\_d\_z horizontal replication, without mixing density and mixing-ratio representations in ghosts. Sentinel-filled, split/periodic boxes expose stale data while checking that water and conserved vapor stay unchanged in every supported dimensional mode.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp#L376).

(unit-speciesprojection-limiteddonorisconservativecompactanddeterministic)=
### `SpeciesProjection.LimitedDonorIsConservativeCompactAndDeterministic`

Several empty fine cells can exhaust one donor's multiplicity. Repopulation must conserve its species mass, retain the donor, discard invalid daughters and choose the same surviving cells on repeated identical inputs, without changing per-particle species, aerosol or runtime metadata.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSpeciesProjection.cpp#L266).

