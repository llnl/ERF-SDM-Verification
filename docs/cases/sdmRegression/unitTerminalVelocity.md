# Terminal velocity

The suites call the fall-speed routines: the Beard liquid-drop speed, the Boehm ice speed and the Frick blend for melting particles. They check their properties on the host (Scalar) and device (Kernel); two further Scalar cases write data files and are skipped unless an environment variable requests them.

Suites: `TerminalVelocityKernel`, `TerminalVelocityScalar`, at ERF commit `5a8145e3f82c`.

## Results, cycle `20261228-5a8145e3-2`

| Test | Dane | Matrix | Tuolumne |
|---|---|---|---|
| {ref}`TerminalVelocityKernel.FallSpeedPropertiesHoldOnDevice <unit-terminalvelocitykernel-fallspeedpropertiesholdondevice>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`TerminalVelocityScalar.DumpCurvesForPlotting <unit-terminalvelocityscalar-dumpcurvesforplotting>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`TerminalVelocityScalar.EvalFromCsv <unit-terminalvelocityscalar-evalfromcsv>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |
| {ref}`TerminalVelocityScalar.FallSpeedPropertiesHoldOnHost <unit-terminalvelocityscalar-fallspeedpropertiesholdonhost>` | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> | <span class="sdmv-green">pass</span> |

## Figures

The tests that write these curves run only when the layer-1 job sets their variables (`ctest_environment` in `case.yaml`); otherwise they are skipped and show as not run.

```{figure} figures/fall_speed_size.svg
:width: 480px
:alt: Fall speed against maximum dimension at air density 1.1 kg m⁻³ (ERF on Dane, lines), with the read-offs of Böhm (1989), Fig

Fall speed against maximum dimension at air density 1.1 kg m⁻³ (ERF on Dane, lines), with the read-offs of Böhm (1989), Fig. 3, as open markers of the colour of their habit. The graupel habits take the mass-dimension relations of Locatelli and Hobbs (1974).
```

```{figure} figures/melting_fall_speed.svg
:width: 480px
:alt: Fall speed of two melting particles of equal mass (equivalent radius 2 mm) against melt fraction (ERF on Dane)

Fall speed of two melting particles of equal mass (equivalent radius 2 mm) against melt fraction (ERF on Dane). Dotted lines mark the speed of each dry ice particle and of the raindrop of the same mass. Air at 1.1 kg m⁻³ and 0 °C.
```

Largest relative difference of each value from the machine that the figures show:

| Curve file | Figures from | Machine | Difference |
|---|---|---|---|
| `terminalVelocityCurves.csv` | Dane | Matrix | 0.0e+00 |
| `terminalVelocityCurves.csv` | Dane | Tuolumne | 0.0e+00 |
| `meltingFallSpeedCurves.csv` | Dane | Matrix | 0.0e+00 |
| `meltingFallSpeedCurves.csv` | Dane | Tuolumne | 0.0e+00 |

## Tests

(unit-terminalvelocitykernel-fallspeedpropertiesholdondevice)=
### `TerminalVelocityKernel.FallSpeedPropertiesHoldOnDevice`

This proves the terminal-velocity routines are callable through the AMReX device path and satisfy the same physical properties as the host scalar test, while keeping all GTest assertions on the host.

Source: [`Tests/Unit/Microphysics/SDM/TerminalVelocity/ERF_GTestTerminalVelocityKernel.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/TerminalVelocity/ERF_GTestTerminalVelocityKernel.cpp#L32).

(unit-terminalvelocityscalar-dumpcurvesforplotting)=
### `TerminalVelocityScalar.DumpCurvesForPlotting`

Emit the fall-speed curves evaluated by the production routines so they can be plotted against published references (Boehm 1989 Fig. 3, Mitra 1990 Fig. 2). This is a data dump, not an assertion: it is skipped unless the environment variable ERF\_TV\_CURVES names an output CSV, so it is a no-op in CI and is driven on demand by the 0D\_ice\_terminal\_velocity run script. Long format: series, x, y (x = max dimension \[mm\] for fall-speed-vs-size series, x = liquid mass fraction for the melting-blend series; y = fall speed \[m/s\], except series "blend\_psi" whose y is the dimensionless weight Psi).

Source: [`Tests/Unit/Microphysics/SDM/TerminalVelocity/ERF_GTestTerminalVelocityScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/TerminalVelocity/ERF_GTestTerminalVelocityScalar.cpp#L45).

(unit-terminalvelocityscalar-evalfromcsv)=
### `TerminalVelocityScalar.EvalFromCsv`

evaluate the production phase-routed fall speed for arbitrary (m\_ice, m\_water, a, c, rho\_air, p, T) tuples, replicating the SD advection step (ERF\_SuperDropletPCAdvection.cpp): water -\> CloudRainShima; pure ice -\> IceBohm on the ice core; mixed -\> Frick blend of the two. Used to Monte-Carlo which attribute/flow combinations produce anomalously large terminal velocities. Reads the input CSV named by ERF\_TV\_EVAL\_IN (columns m\_ice,m\_water,a,c,rho,p,T) and writes m\_ice,...,T,vterm,phase to ERF\_TV\_EVAL\_OUT; skipped otherwise.

Source: [`Tests/Unit/Microphysics/SDM/TerminalVelocity/ERF_GTestTerminalVelocityScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/TerminalVelocity/ERF_GTestTerminalVelocityScalar.cpp#L146).

(unit-terminalvelocityscalar-fallspeedpropertiesholdonhost)=
### `TerminalVelocityScalar.FallSpeedPropertiesHoldOnHost`

The hydrometeor fall-speed routines feed the SDM sedimentation step. This host test proves, property by property, that the Beard liquid-drop speed with the Gunn-Kinzer 4 mm clamp, the Boehm ice speed (cross-checked against Boehm 1989 Fig. 3 magnitudes), and the Frick melting-particle blend all behave correctly. Each metric is built to return zero when its property holds; see ERF\_GTestTerminalVelocityCommon.H.

Source: [`Tests/Unit/Microphysics/SDM/TerminalVelocity/ERF_GTestTerminalVelocityScalar.cpp`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/Unit/Microphysics/SDM/TerminalVelocity/ERF_GTestTerminalVelocityScalar.cpp#L29).

