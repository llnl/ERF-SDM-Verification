# Riming

The suites call the `SDRiming` helpers for the Heymsfield-Pflaum (1985) rime density and the ice surface temperature. They check density bounds, densification with impact speed and the surface heating, on the host (Scalar) and device (Kernel).

Suites: `RimingKernel`, `RimingScalar`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`RimingKernel.RimePropertiesHoldOnDevice <unit-rimingkernel-rimepropertiesholdondevice>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`RimingScalar.RimePropertiesHoldOnHost <unit-rimingscalar-rimepropertiesholdonhost>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-rimingkernel-rimepropertiesholdondevice)=
### `RimingKernel.RimePropertiesHoldOnDevice`

prove the rime-density and ice-surface-temperature helpers are callable through the AMReX device path and satisfy the same physical properties as the host scalar test, with all assertions on the host.

Source: [`Tests/Unit/Microphysics/SDM/Riming/ERF_GTestRimingKernel.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Riming/ERF_GTestRimingKernel.cpp#L29).

(unit-rimingscalar-rimepropertiesholdonhost)=
### `RimingScalar.RimePropertiesHoldOnHost`

ERF sets the density of rime accreted onto ice from the Heymsfield-Pflaum (1985) parameterization and the ice surface temperature (Source/Particles/ERF\_SuperDropletPCRiming.H, SDRiming). This checks the rime density bounds and impact-speed densification, the deposition-heating sign and monotonicity of the ice surface temperature, and the viscosity helper -- all on the host.

Source: [`Tests/Unit/Microphysics/SDM/Riming/ERF_GTestRimingScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Riming/ERF_GTestRimingScalar.cpp#L13).

