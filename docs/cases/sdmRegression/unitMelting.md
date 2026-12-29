# Melting

The suites call `dMdt::meltRate`, the Seifert-Beheng (2006) melting rate, and check its sign above 0 C, increase with temperature, ventilation enhancement, size dependence and freezing-point threshold, on the host (Scalar) and device (Kernel).

Suites: `MeltingKernel`, `MeltingScalar`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`MeltingKernel.MeltRatePropertiesHoldOnDevice <unit-meltingkernel-meltratepropertiesholdondevice>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`MeltingScalar.MeltRatePropertiesHoldOnHost <unit-meltingscalar-meltratepropertiesholdonhost>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-meltingkernel-meltratepropertiesholdondevice)=
### `MeltingKernel.MeltRatePropertiesHoldOnDevice`

prove dMdt::meltRate is callable through the AMReX device path and satisfies the same physical properties as the host scalar test, with all assertions on the host.

Source: [`Tests/Unit/Microphysics/SDM/Melting/ERF_GTestMeltingKernel.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Melting/ERF_GTestMeltingKernel.cpp#L29).

(unit-meltingscalar-meltratepropertiesholdonhost)=
### `MeltingScalar.MeltRatePropertiesHoldOnHost`

ERF melts ice super-droplets at the Seifert-Beheng (2006, Eq. 72) rate (Source/Particles/ERF\_SuperDropletPCMassChange.H, dMdt::meltRate). This checks the melt sign above 0 C, acceleration with temperature, ventilation enhancement, the capacitance size dependence, and the freezing-point threshold -- all on the host.

Source: [`Tests/Unit/Microphysics/SDM/Melting/ERF_GTestMeltingScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Melting/ERF_GTestMeltingScalar.cpp#L12).

