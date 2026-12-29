# Freezing

The suites call `INAS_Niemand2012` for the ice-nucleation active-site density, freezing probability and inverse-CDF sampling of the freezing temperature. They check monotonicity, the round trip and the limiting cases on the host (Scalar) and device (Kernel).

Suites: `FreezingKernel`, `FreezingScalar`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`FreezingKernel.INASPropertiesHoldOnDevice <unit-freezingkernel-inaspropertiesholdondevice>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`FreezingScalar.INASPropertiesHoldOnHost <unit-freezingscalar-inaspropertiesholdonhost>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-freezingkernel-inaspropertiesholdondevice)=
### `FreezingKernel.INASPropertiesHoldOnDevice`

prove the INAS\_Niemand2012 density, freezing probability, and inverse-CDF sampler are callable through the AMReX device path and satisfy the same physical properties as the host scalar test, with all assertions on the host.

Source: [`Tests/Unit/Microphysics/SDM/Freezing/ERF_GTestFreezingKernel.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Freezing/ERF_GTestFreezingKernel.cpp#L29).

(unit-freezingscalar-inaspropertiesholdonhost)=
### `FreezingScalar.INASPropertiesHoldOnHost`

ERF assigns each ice-nucleating super-droplet a freezing temperature from the Niemand et al. (2012) INAS density (Source/Particles/ERF\_SuperDropletPCDefinitions.H, INAS\_Niemand2012). This checks the n\_s and P\_freeze monotonicities, the inverse-CDF round-trip, and the homogeneous-freezing and clamping edge cases -- all on the host.

Source: [`Tests/Unit/Microphysics/SDM/Freezing/ERF_GTestFreezingScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Freezing/ERF_GTestFreezingScalar.cpp#L12).

