# SDM_Congestus3D

Cloud cases, ERF test `SDM_Congestus3D` at commit `5a8145e3f82c`.

A three-dimensional 6.4 km x 6.4 km x 10 km congestus domain (32 x 32 x 50 cells) is initialized from a sounding, with a surface layer and spatially varying heating and moistening. Ammonium sulfate super-droplets undergo phase change, Hall coalescence, advection and sedimentation for 20 steps of 0.5 s.

- Processes: condensation, coalescence, advection, sedimentation.
- Compared: Plotfile plt00020 against the machine's gold file with fcompare (relative tolerance 5e-13, absolute tolerance 5e-13).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Congestus3D/SDM_Congestus3D.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Congestus3D/SDM_Congestus3D.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Congestus3D.i erf.vert_implicit=false erf.input_sounding_file=input_sounding > SDM_Congestus3D.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 5e-13 --abs_tol 5e-13 SDM_Congestus3D plt00020
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 6.1 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 7.8 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 23.1 |
