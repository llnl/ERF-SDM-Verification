# Condensation

The suites exercise the warm-phase dR^2/dt growth equation of `SDMassChangeUtils_LV`, its time integration and the ventilation factor: r^2 law, curvature and solute limits, activation and growth or evaporation sign. The Scalar suite runs on the host, including single-precision implicit solves; the Kernel suite runs on the device.

Suites: `CondensationKernel`, `CondensationScalar`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`CondensationKernel.GrowthPropertiesHoldOnDevice <unit-condensationkernel-growthpropertiesholdondevice>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`CondensationScalar.FloatBackwardEulerRetainsResolvableShortStepExchange <unit-condensationscalar-floatbackwardeulerretainsresolvableshortstepexchange>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`CondensationScalar.FloatNewtonResolvesSmallPositiveRadiusSquared <unit-condensationscalar-floatnewtonresolvessmallpositiveradiussquared>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`CondensationScalar.GrowthPropertiesHoldOnHost <unit-condensationscalar-growthpropertiesholdonhost>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Tests

(unit-condensationkernel-growthpropertiesholdondevice)=
### `CondensationKernel.GrowthPropertiesHoldOnDevice`

prove the dRsqdt growth equation, the TI::rk3bs integrator, and the ventilation factor are callable through the AMReX device path and satisfy the same physical properties as the host scalar test, with all assertions on the host.

Source: [`Tests/Unit/Microphysics/SDM/Condensation/ERF_GTestCondensationKernel.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Condensation/ERF_GTestCondensationKernel.cpp#L29).

(unit-condensationscalar-floatbackwardeulerretainsresolvableshortstepexchange)=
### `CondensationScalar.FloatBackwardEulerRetainsResolvableShortStepExchange`

A Newton tolerance below float resolution can reject resolvable short steps and suppress physical exchange. Independently bracketed implicit roots for both signs distinguish that loss from an unresolvably weak fixture.

Source: [`Tests/Unit/Microphysics/SDM/Condensation/ERF_GTestCondensationScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Condensation/ERF_GTestCondensationScalar.cpp#L43).

(unit-condensationscalar-floatnewtonresolvessmallpositiveradiussquared)=
### `CondensationScalar.FloatNewtonResolvesSmallPositiveRadiusSquared`

At small positive R^2, float residual/step squares can vanish and suppress resolvable corrections. A manufactured constant-rate equation isolates both stopping paths against an analytic root, including a zero initial guess, independently of the small-radius particle-physics Jacobian.

Source: [`Tests/Unit/Microphysics/SDM/Condensation/ERF_GTestCondensationScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Condensation/ERF_GTestCondensationScalar.cpp#L88).

(unit-condensationscalar-growthpropertiesholdonhost)=
### `CondensationScalar.GrowthPropertiesHoldOnHost`

ERF's warm-phase super-droplet growth integrates dR^2/dt with the Koehler curvature and solute terms (Source/Particles/ERF\_SuperDropletPCMassChange.H, SDMassChangeUtils\_LV). This checks the diffusional r^2-law, the growth/evaporation sign, the Kelvin and Raoult limits, Koehler equilibrium and activation, the time-integrated growth, and the ventilation factor -- all on the host.

Source: [`Tests/Unit/Microphysics/SDM/Condensation/ERF_GTestCondensationScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/Condensation/ERF_GTestCondensationScalar.cpp#L33).

