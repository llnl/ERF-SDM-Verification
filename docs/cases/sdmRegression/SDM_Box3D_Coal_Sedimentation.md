# SDM_Box3D_Coal_Sedimentation

Box tests, ERF test `SDM_Box3D_Coal_Sedimentation` at commit `5a8145e3f82c`.

A three-dimensional periodic box of 200 m x 200 m x 100 m (8 x 8 x 4 cells) without flow or gravity holds 64 super-droplets per cell with exponentially distributed water mass (number density 8.39e6 m^-3). Coalescence with the sedimentation kernel runs for 4000 steps of 0.05 s with coalescence bins of 4 x 4 x 4 cells.

- Processes: coalescence.
- Compared: Plotfile plt04000 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Box3D_Coal_Sedimentation/SDM_Box3D_Coal_Sedimentation.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Box3D_Coal_Sedimentation/SDM_Box3D_Coal_Sedimentation.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Box3D_Coal_Sedimentation.i erf.vert_implicit=false > SDM_Box3D_Coal_Sedimentation.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_Box3D_Coal_Sedimentation plt04000
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 15.7 |
| Matrix | <span class="sdmv-grey">not run</span> | - |
| Tuolumne | <span class="sdmv-grey">not run</span> | - |
