# Anelastic thermodynamics

The suite checks that the SDM model takes pressure and temperature from the base state on anelastic levels and from the equation of state on compressible levels. It covers saturation, latent heating with a fixed Exner function, invalid inputs, reallocation and restart.

Suites: `SDMAnelasticThermodynamics`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`SDMAnelasticThermodynamics.ActiveParticleSubstepsKeepPressureAndConserveDryAirReferencedMass <unit-sdmanelasticthermodynamics-activeparticlesubstepskeeppressureandconservedryairreferencedmass>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.AllFourParticleLatentSitesUseFixedExner <unit-sdmanelasticthermodynamics-allfourparticlelatentsitesusefixedexner>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.CompressibleIgnoresBasePointerAndCustomCp <unit-sdmanelasticthermodynamics-compressibleignoresbasepointerandcustomcp>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.CopyInReseedsPressureAfterArrayReallocation <unit-sdmanelasticthermodynamics-copyinreseedspressureafterarrayreallocation>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.CopyInUsesHydrostaticPressureAndConfiguredCp <unit-sdmanelasticthermodynamics-copyinuseshydrostaticpressureandconfiguredcp>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.MissingOrIncompatibleBaseFailsBeforeCopyIn <unit-sdmanelasticthermodynamics-missingorincompatiblebasefailsbeforecopyin>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.RestartFinishInitPreservesCheckpointedCondensate <unit-sdmanelasticthermodynamics-restartfinishinitpreservescheckpointedcondensate>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.SaturationUsesBasePressureInPaForWaterIceAndSpecies <unit-sdmanelasticthermodynamics-saturationusesbasepressureinpaforwatericeandspecies>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.SequentialLatentSourcesUseFixedExnerWithBothSigns <unit-sdmanelasticthermodynamics-sequentiallatentsourcesusefixedexnerwithbothsigns>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMAnelasticThermodynamics.SharedModelSelectsEachLevelIndependently <unit-sdmanelasticthermodynamics-sharedmodelselectseachlevelindependently>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-sdmanelasticthermodynamics-activeparticlesubstepskeeppressureandconservedryairreferencedmass)=
### `SDMAnelasticThermodynamics.ActiveParticleSubstepsKeepPressureAndConserveDryAirReferencedMass`

Real particle exchange must preserve dry-air-referenced reservoirs and held base pressure across active substeps and split boxes. Inspecting the next substep also detects an erroneous EOS pressure refresh.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L505).

(unit-sdmanelasticthermodynamics-allfourparticlelatentsitesusefixedexner)=
### `SDMAnelasticThermodynamics.AllFourParticleLatentSitesUseFixedExner`

A correct helper does not prove that every particle process uses it. Measuring actual exchange and theta changes at all four active latent sites detects a missed call site or reuse of the evolving theta/T factor.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L585).

(unit-sdmanelasticthermodynamics-compressibleignoresbasepointerandcustomcp)=
### `SDMAnelasticThermodynamics.CompressibleIgnoresBasePointerAndCustomCp`

Anelastic support must not change compressible EOS arithmetic. An unusable base-state argument must be ignored on a compressible level, even when a nondefault c\_p is configured.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L253).

(unit-sdmanelasticthermodynamics-copyinreseedspressureafterarrayreallocation)=
### `SDMAnelasticThermodynamics.CopyInReseedsPressureAfterArrayReallocation`

Reallocated AMR state must receive current base pressure and temperature over its new ghost extent, not stale values from an earlier allocation or a retained base-state pointer.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L331).

(unit-sdmanelasticthermodynamics-copyinuseshydrostaticpressureandconfiguredcp)=
### `SDMAnelasticThermodynamics.CopyInUsesHydrostaticPressureAndConfiguredCp`

Anelastic copy-in must use cellwise base pressure, including physical ghosts. Varying c\_p and box layouts detects EOS fallback, a fixed exponent, or incomplete pressure/temperature fills.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L233).

(unit-sdmanelasticthermodynamics-missingorincompatiblebasefailsbeforecopyin)=
### `SDMAnelasticThermodynamics.MissingOrIncompatibleBaseFailsBeforeCopyIn`

Missing pressure, incompatible layouts or ghosts, unconfigured levels, and invalid c\_p must be rejected before source kernels can consume inconsistent thermodynamic inputs.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L290).

(unit-sdmanelasticthermodynamics-restartfinishinitpreservescheckpointedcondensate)=
### `SDMAnelasticThermodynamics.RestartFinishInitPreservesCheckpointedCondensate`

Checkpointed condensate can be a fine-level average that differs from local particle deposition. Restart initialization must preserve it rather than perturb the moisture-dependent resumed dynamics.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L513).

(unit-sdmanelasticthermodynamics-saturationusesbasepressureinpaforwatericeandspecies)=
### `SDMAnelasticThermodynamics.SaturationUsesBasePressureInPaForWaterIceAndSpecies`

Correct temperature alone can hide an incorrect saturation pressure source. Independent water, ice, and additional-species expectations detect EOS fallback or a Pa/hPa conversion error.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L424).

(unit-sdmanelasticthermodynamics-sequentiallatentsourcesusefixedexnerwithbothsigns)=
### `SDMAnelasticThermodynamics.SequentialLatentSourcesUseFixedExnerWithBothSigns`

Temperature is lagged within a substep while theta changes. Sequential sources with both signs expose the spurious feedback from theta/T on anelastic levels while checking the compressible rule independently.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L339).

(unit-sdmanelasticthermodynamics-sharedmodelselectseachlevelindependently)=
### `SDMAnelasticThermodynamics.SharedModelSelectsEachLevelIndependently`

One SDM instance serves all AMR levels. Both mode orders and repeated level switches must select the current level's pressure source, rather than retaining the first or most recently used level's mode.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestAnelasticThermodynamics.cpp#L273).

