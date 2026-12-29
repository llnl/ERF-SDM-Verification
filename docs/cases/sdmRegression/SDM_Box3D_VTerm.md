# SDM_Box3D_VTerm

Box tests, ERF test `SDM_Box3D_VTerm` at commit `5a8145e3f82c`.

A three-dimensional 8 m x 8 m x 4 m box (8 x 8 x 4 cells) holds super-droplets with a water mass of 4.19e-6 kg (1 mm radius). One step of 0.00125 s under gravity, without phase change or coalescence, exercises the terminal velocity.

- Processes: sedimentation.
- Compared: Plotfile plt00001 against the machine's gold file with fcompare (relative tolerance 5e-13, absolute tolerance 1e-14).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Box3D_VTerm/SDM_Box3D_VTerm.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Box3D_VTerm/SDM_Box3D_VTerm.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Box3D_VTerm.i erf.vert_implicit=false > SDM_Box3D_VTerm.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 5e-13 --abs_tol 1e-14 SDM_Box3D_VTerm plt00001
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 1.0 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 6.9 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 19.6 |
