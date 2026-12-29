# SDM_Bubble2D_Adv_wInjection

Bubble tests, ERF test `SDM_Bubble2D_Adv_wInjection` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km moist warm-bubble domain (200 x 100 cells in x and z) starts without super-droplets and runs 50 steps of 0.5 s with particle advection and no gravity, phase change or coalescence. Three injections add NaCl super-droplets: two uniform boxes with opposite inflow velocities, one of them limited to 10-15 s, and one bubble-shaped region active for 0-20 s.

- Processes: advection, injection.
- Compared: Plotfile plt00050 against the machine's gold file with fcompare (relative tolerance 5e-12, absolute tolerance 5e-12). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble2D_Adv_wInjection/SDM_Bubble2D_Adv_wInjection.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble2D_Adv_wInjection/SDM_Bubble2D_Adv_wInjection.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble2D_Adv_wInjection.i erf.vert_implicit=false > SDM_Bubble2D_Adv_wInjection.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 5e-12 --abs_tol 5e-12 SDM_Bubble2D_Adv_wInjection plt00050
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 11.1 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 8.0 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 24.0 |
