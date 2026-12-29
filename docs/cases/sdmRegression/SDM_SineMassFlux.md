# SDM_SineMassFlux

Column tests, ERF test `SDM_SineMassFlux` at commit `5a8145e3f82c`.

A column of 400 m x 400 m x 2975 m (4 x 4 x 50 cells) uses a prescribed sinusoidal mass flux (`prescribed_advection`, `dimensionality = one_d_z`). Log-normal ammonium sulfate super-droplets, 128 per cell, undergo condensation and advection for 50 steps of 0.25 s without sedimentation or coalescence.

- Processes: condensation, advection.
- Compared: Plotfile plt00050 against the machine's gold file with fcompare (relative tolerance 1e-14, absolute tolerance 1e-14). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SineMassFlux/SDM_SineMassFlux.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SineMassFlux/SDM_SineMassFlux.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_SineMassFlux.i erf.vert_implicit=false erf.input_sounding_file=input_sounding > SDM_SineMassFlux.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-14 --abs_tol 1e-14 SDM_SineMassFlux plt00050
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 6.1 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 8.1 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 22.6 |
