# SDM_Bubble2D_PerBoxInjection

Bubble tests, ERF test `SDM_Bubble2D_PerBoxInjection` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km moist warm-bubble domain (200 x 100 cells in x and z) starts without super-droplets and runs 50 steps of 0.5 s with particle advection and no gravity, phase change or coalescence. One injection omits `particles_per_cell` and scatters about 10 super-droplets per step over the injection box, with a multiplicity of about 100 set by `min_multiplicity`.

- Processes: advection, injection.
- Compared: Plotfile plt00050 against the machine's gold file with fcompare (relative tolerance 5e-12, absolute tolerance 5e-12). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble2D_PerBoxInjection/SDM_Bubble2D_PerBoxInjection.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble2D_PerBoxInjection/SDM_Bubble2D_PerBoxInjection.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble2D_PerBoxInjection.i erf.vert_implicit=false > SDM_Bubble2D_PerBoxInjection.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 5e-12 --abs_tol 5e-12 SDM_Bubble2D_PerBoxInjection plt00050
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 4.1 |
| Matrix | <span class="sdmv-green">pass</span> | 7.7 |
| Tuolumne | <span class="sdmv-green">pass</span> | 23.8 |
