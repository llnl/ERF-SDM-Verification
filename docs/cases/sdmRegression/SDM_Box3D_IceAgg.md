# SDM_Box3D_IceAgg

Box tests, ERF test `SDM_Box3D_IceAgg` at commit `5a8145e3f82c`.

A three-dimensional periodic box of 200 m x 200 m x 100 m (8 x 8 x 4 cells) holds 64 ice super-droplets per cell with exponentially distributed mass (number density 8.4e5 m^-3, apparent density 100 kg m^-3). Ice-ice collection runs for 4500 steps of 1 s without flow, gravity or phase change.

- Processes: aggregation.
- Compared: Plotfile plt04500 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Box3D_IceAgg/SDM_Box3D_IceAgg.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Box3D_IceAgg/SDM_Box3D_IceAgg.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Box3D_IceAgg.i erf.vert_implicit=false > SDM_Box3D_IceAgg.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_Box3D_IceAgg plt04500
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 22.8 |
| Matrix | <span class="sdmv-grey">not run</span> | - |
| Tuolumne | <span class="sdmv-grey">not run</span> | - |
