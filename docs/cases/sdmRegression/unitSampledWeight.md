# Sampled weight

The suite tests `SDSampledWeight` and `SD_sampled_scale`, which combine the weights of independently sampled components into a super-droplet multiplicity and rescale them per cell.

Suites: `SDMSampledWeight`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`SDMSampledWeight.CellScaleFallsBackForVanishingWeights <unit-sdmsampledweight-cellscalefallsbackforvanishingweights>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMSampledWeight.CellScaleForEitherSign <unit-sdmsampledweight-cellscaleforeithersign>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMSampledWeight.ConstantsAloneAdd <unit-sdmsampledweight-constantsaloneadd>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMSampledWeight.NegativeNumberDensityKeepsTheSign <unit-sdmsampledweight-negativenumberdensitykeepsthesign>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMSampledWeight.OneVaryingComponentIgnoresConstants <unit-sdmsampledweight-onevaryingcomponentignoresconstants>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`SDMSampledWeight.VaryingWeightsMultiplyInAnyOrder <unit-sdmsampledweight-varyingweightsmultiplyinanyorder>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-sdmsampledweight-cellscalefallsbackforvanishingweights)=
### `SDMSampledWeight.CellScaleFallsBackForVanishingWeights`

No comment in the source.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp#L68).

(unit-sdmsampledweight-cellscaleforeithersign)=
### `SDMSampledWeight.CellScaleForEitherSign`

No comment in the source.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp#L59).

(unit-sdmsampledweight-constantsaloneadd)=
### `SDMSampledWeight.ConstantsAloneAdd`

No comment in the source.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp#L17).

(unit-sdmsampledweight-negativenumberdensitykeepsthesign)=
### `SDMSampledWeight.NegativeNumberDensityKeepsTheSign`

No comment in the source.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp#L50).

(unit-sdmsampledweight-onevaryingcomponentignoresconstants)=
### `SDMSampledWeight.OneVaryingComponentIgnoresConstants`

No comment in the source.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp#L25).

(unit-sdmsampledweight-varyingweightsmultiplyinanyorder)=
### `SDMSampledWeight.VaryingWeightsMultiplyInAnyOrder`

No comment in the source.

Source: [`Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/ERF_GTestSDSampledWeight.cpp#L34).

