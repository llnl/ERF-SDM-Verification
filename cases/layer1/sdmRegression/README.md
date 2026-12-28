# sdmRegression

The SDM regression tests of the `ERF` test suite (CTest names containing `SDM`), run in the
`ERF` build of the cycle and compared with the machine-specific gold files
(`ERF_SDM_VERIF_GOLD_FILES`), and the GoogleTest suites of the SDM processes (condensation,
coalescence, freezing, deposition, melting, riming, fall speed, material properties), which
check the process routines against reference values. `ctest_regex` in `case.yaml` selects both.
A passed test is green. A failed regression test whose `ERF` run finished cleanly differs from
its gold file and is orange; a regression test whose run crashed or wrote a NaN, and a failed
unit test, are red and stop layers 2 and 3 on the machine.

GPU builds of `ERF` leave out the collision tests (`SDM_Box3D_Coal_*`, `SDM_Box3D_IceAgg`,
`SDM_RimingShaft`), so on GPUs coalescence, aggregation and riming are verified by layer 2 only.

| Entry | Contents |
|---|---|
| `case.yaml` | CTest selection, time limit per test, resources per machine |
