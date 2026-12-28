# sdmRegression

The SDM tests of the `ERF` test suite (CTest names matching `SDM`), run in the `ERF` build of
the cycle and compared with the machine-specific gold files of the site (`gold_files_dir` in the
site file). A passed test is green. A failed test whose `ERF` run finished cleanly differs from
its gold file and is orange; a test whose run crashed or wrote a NaN is red and stops layers 2
and 3 on the machine.

GPU builds of `ERF` leave out the collision tests (`SDM_Box3D_Coal_*`, `SDM_Box3D_IceAgg`,
`SDM_RimingShaft`), so on GPUs coalescence, aggregation and riming are verified by layer 2 only.

| Entry | Contents |
|---|---|
| `case.yaml` | CTest selection, time limit per test, resources per machine |
