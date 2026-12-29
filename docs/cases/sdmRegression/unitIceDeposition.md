# Ice deposition

The suites call the deposition and sublimation routines (`dMdt::rhs_func` and the ice habit growth) and check the plate and column habits of Takahashi et al. (1991) and the sign of the mass rate, on the host (Scalar) and device (Kernel). MaterialProperties checks molecular diffusion against an atmospheric reference.

Suites: `IceDepositionKernel`, `IceDepositionScalar`, `MaterialProperties`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`IceDepositionKernel.HabitOnDeviceMatchesTakahashi <unit-icedepositionkernel-habitondevicematchestakahashi>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`IceDepositionKernel.SublimationSignOnDevice <unit-icedepositionkernel-sublimationsignondevice>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`IceDepositionScalar.DendriteRegimeGrowsLargest <unit-icedepositionscalar-dendriteregimegrowslargest>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`IceDepositionScalar.DumpCurvesForPlotting <unit-icedepositionscalar-dumpcurvesforplotting>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`IceDepositionScalar.HabitTransitionsMatchTakahashi <unit-icedepositionscalar-habittransitionsmatchtakahashi>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`IceDepositionScalar.SublimationShrinksAtSubsaturation <unit-icedepositionscalar-sublimationshrinksatsubsaturation>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`MaterialProperties.MolecularDiffusionMatchesAtmosphericReference <unit-materialproperties-moleculardiffusionmatchesatmosphericreference>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Figures

The tests that write these curves run only when the layer-1 job sets their variables (`ctest_environment` in `case.yaml`); otherwise they are skipped and show as not run.

```{figure} figures/deposition_mass_ug.svg
:width: 480px
:alt: Crystal mass of a single crystal after 10 min at water saturation against temperature

Crystal mass of a single crystal after 10 min at water saturation against temperature.
```

```{figure} figures/deposition_phi.svg
:width: 480px
:alt: Aspect ratio c/a of a single crystal after 10 min at water saturation against temperature

Aspect ratio c/a of a single crystal after 10 min at water saturation against temperature.
```

```{figure} figures/deposition_rho.svg
:width: 480px
:alt: Apparent density of a single crystal after 10 min at water saturation against temperature

Apparent density of a single crystal after 10 min at water saturation against temperature.
```

```{figure} figures/deposition_axes.svg
:width: 480px
:alt: Semi-axis lengths a and c of the crystal against temperature

Semi-axis lengths a and c of the crystal against temperature.
```

Largest relative difference of each value from the machine that the figures show:

| Curve file | Figures from | Machine | Difference |
|---|---|---|---|
| `iceDepositionCurves.csv` | Dane | Matrix | 0.0e+00 |
| `iceDepositionCurves.csv` | Dane | Tuolumne | 0.0e+00 |

## Tests

(unit-icedepositionkernel-habitondevicematchestakahashi)=
### `IceDepositionKernel.HabitOnDeviceMatchesTakahashi`

prove the deposition/habit routines are callable through the AMReX device path and reproduce the TH91 habit (plate at -15 C, column at -6 C) on the device, with all assertions on the host.

Source: [`Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionKernel.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionKernel.cpp#L47).

(unit-icedepositionkernel-sublimationsignondevice)=
### `IceDepositionKernel.SublimationSignOnDevice`

prove the deposition/sublimation mass rate (dMdt::rhs\_func) runs on the device and keeps the right sign -- growth when supersaturated over ice, mass loss (sublimation) when subsaturated.

Source: [`Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionKernel.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionKernel.cpp#L68).

(unit-icedepositionscalar-dendriteregimegrowslargest)=
### `IceDepositionScalar.DendriteRegimeGrowsLargest`

the dendrite regime near -15 C is the mass and a-axis maximum in TH91; the crystal there should outgrow the colder -23 C crystal.

Source: [`Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp#L70).

(unit-icedepositionscalar-dumpcurvesforplotting)=
### `IceDepositionScalar.DumpCurvesForPlotting`

emit mass, a-, c-axis, aspect ratio and apparent density vs T from the production routines so they can be plotted against TH91 (Welss Fig.10). Skipped unless ERF\_ICEDEP\_CURVES names an output CSV (no-op in CI).

Source: [`Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp#L97).

(unit-icedepositionscalar-habittransitionsmatchtakahashi)=
### `IceDepositionScalar.HabitTransitionsMatchTakahashi`

ERF's ice habit is set by the Chen-Lamb inherent growth ratio Gamma(T). Takahashi et al. (1991) show plates (phi=c/a \< 1) near -15 C and columns (phi \> 1) near -6 C. This grows a single crystal for 10 min at constant T and water saturation through the production deposition routines and checks that the predicted habit follows that signature.

Source: [`Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp#L49).

(unit-icedepositionscalar-sublimationshrinksatsubsaturation)=
### `IceDepositionScalar.SublimationShrinksAtSubsaturation`

deposition and sublimation are the two branches of the same production routine (dMdt::rhs\_func), whose mass rate is proportional to S-1. The crystal grows when the air is supersaturated over ice and sublimates (loses mass) when subsaturated, with magnitude scaling with \|S-1\|.

Source: [`Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp#L82).

(unit-materialproperties-moleculardiffusionmatchesatmosphericreference)=
### `MaterialProperties.MolecularDiffusionMatchesAtmosphericReference`

Ice vapor diffusion must remain positive and accurate in SINGLE. An independent atmospheric reference detects thermal-energy underflow and mixing-energy precision loss before they produce nonfinite deposition rates.

Source: [`Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/IceDeposition/ERF_GTestIceDepositionScalar.cpp#L14).

