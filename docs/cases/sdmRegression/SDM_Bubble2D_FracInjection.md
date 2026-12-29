# SDM_Bubble2D_FracInjection

Bubble tests, ERF test `SDM_Bubble2D_FracInjection` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km moist warm-bubble domain (200 x 100 cells in x and z) starts without super-droplets and runs 50 steps of 0.5 s with particle advection and no gravity, phase change or coalescence. One injection with `particles_per_cell = 1` requests 0.1 super-droplet per cell per step, so the fractional amounts accumulate to one super-droplet per cell every 10 steps.

- Processes: advection, injection.
- Compared: Plotfile plt00050 against the machine's gold file with fcompare (relative tolerance 5e-12, absolute tolerance 5e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble2D_FracInjection/SDM_Bubble2D_FracInjection.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble2D_FracInjection/SDM_Bubble2D_FracInjection.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble2D_FracInjection.i erf.vert_implicit=false > SDM_Bubble2D_FracInjection.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 5e-12 --abs_tol 5e-12 SDM_Bubble2D_FracInjection plt00050
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 4.5 |
| Matrix | <span class="sdmv-green">pass</span> | 7.7 |
| Tuolumne | <span class="sdmv-green">pass</span> | 19.2 |
