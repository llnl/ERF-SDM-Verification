# Overview of the ERF test suite

Case `sdmRegression` (`cases/layer1/sdmRegression`).

Layer 1: the SDM tests of the ERF test suite on each machine, with the ERF build of the cycle.
The case verifies that the process routines and short runs reproduce their reference values and
the gold files of the machine. The [group pages](regressionTests.md) list the tests, with a page per
regression test and per group of unit tests.

## Physics

- Processes: condensation and evaporation, coalescence, sedimentation, freezing, deposition,
  sublimation, riming, aggregation and melting.
- Reference: the gold files of each machine (regression tests) and the reference values in the
  GoogleTest suites (unit tests).

## Set-up

- Selection: `ctest -R` with the `ctest_regex` of `case.yaml`:

  ```text
  SDM|^(Coalescence|Condensation|Freezing|IceDeposition|Melting|Riming|TerminalVelocity)(Kernel|Scalar)\.|^(MaterialProperties|SpeciesProjection)\.
  ```

- The first alternative selects every CTest test whose name contains `SDM`. These include the
  gold-file regression tests of the ERF test suite.
- The other alternatives select the unit test suites:

  | Suite | Checks |
  |---|---|
  | `CoalescenceKernel`, `CoalescenceScalar` | collision kernels and collision updates |
  | `CondensationKernel`, `CondensationScalar` | condensation and evaporation |
  | `FreezingKernel`, `FreezingScalar` | freezing |
  | `IceDepositionKernel`, `IceDepositionScalar` | deposition and sublimation |
  | `MeltingKernel`, `MeltingScalar` | melting |
  | `RimingKernel`, `RimingScalar` | riming |
  | `TerminalVelocityKernel`, `TerminalVelocityScalar` | fall speeds |
  | `MaterialProperties` | material properties |
  | `SpeciesProjection` | species projection |

- Gold files: one set per machine under `ERF_SDM_VERIF_GOLD_FILES`, in the `gpu/` or `cpu/`
  subdirectory of the machine when it exists. The build turns on the SDM tests that need
  machine-specific gold files (`ERF_TEST_ENABLE_EXTRA_SDM_TESTS`) when a gold set is given.
- `sdmverify gold save` writes a new gold set from the clean layer-1 tests of a cycle.
- Each regression test compares a plotfile with its gold plotfile with `fcompare`, to the
  relative and absolute tolerances that the ERF test list sets for that test.

## Colours

| Colour | Meaning |
|---|---|
| green | the test passed |
| orange | the test failed and its ERF log is complete, without NaN or abort: the output differs from the gold file |
| red | the test failed and its ERF log is missing, incomplete, or has a NaN or abort marker |
| grey | the test did not run or was skipped; without gold files the whole step is grey |

- A failed unit test is red, as it has no ERF log.
- A red regression test (an ERF run) fails the step and stops layers 2 and 3 on the machine. A red
  unit test makes the step red, but layers 2 and 3 still run: a unit test exercises one function,
  and the layer-2 cases test the processes themselves.
- Orange tests do not stop the cycle.

## Curves of the unit tests

Three unit tests write curves when the layer-1 job sets their variables (`ctest_environment` in
`case.yaml`); otherwise they are skipped:

| Test | Variables | Curves | Page |
|---|---|---|---|
| `IceDepositionScalar.DumpCurvesForPlotting` | `ERF_ICEDEP_CURVES` | mass, semi-axes, aspect ratio and apparent density of a single crystal grown for 10 min at water saturation, from -23 C to -3 C, against Takahashi et al. (1991) | [Ice deposition](sdmRegression/unitIceDeposition.md) |
| `TerminalVelocityScalar.DumpCurvesForPlotting` | `ERF_TV_CURVES` | fall speed of drops and ice habits against maximum dimension, against Böhm (1989) and Stokes' law | [Terminal velocity](sdmRegression/unitTerminalVelocity.md) |
| `TerminalVelocityScalar.EvalFromCsv` | `ERF_TV_EVAL_IN`, `ERF_TV_EVAL_OUT` | fall speed of two melting particles of equal mass against melt fraction (`meltingFallSpeedInput.csv`) | [Terminal velocity](sdmRegression/unitTerminalVelocity.md) |

The pages show the curves of one machine and the largest relative difference of the other
machines from it.

## Members and cost

- Deterministic: one run of each test, with no ensemble.
- One CTest job per machine: one node, walltime limit 1 h on Dane, Matrix and Tuolumne.
- Time limit per test: `ctest --timeout` of 1800 s; a `TIMEOUT` property set by the ERF test
  list takes precedence.

## Notes

- GPU builds of ERF leave out the collision tests (`SDM_Box3D_Coal_*`, `SDM_Box3D_IceAgg`,
  `SDM_RimingShaft`): pair sampling and reduction order differ there. On GPUs, coalescence,
  aggregation and riming are verified by the layer-2 cases only.
