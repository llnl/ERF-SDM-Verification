# SDM_Bubble2D_Adv_AMR1

Bubble tests, ERF test `SDM_Bubble2D_Adv_AMR1` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km domain (100 x 50 base cells) with a 20 K warm bubble carries NaCl super-droplets seeded inside a 1 km radius region, 4 per cell, advected without gravity, phase change or coalescence. One refined level follows the super-droplet count (`sdm_count_refine`), with regridding every 10 steps, for 50 steps of 0.5 s.

- Processes: advection, regridding.
- Compared: Plotfile plt00050 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble2D_Adv_AMR1/SDM_Bubble2D_Adv_AMR1.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble2D_Adv_AMR1/SDM_Bubble2D_Adv_AMR1.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble2D_Adv_AMR1.i erf.vert_implicit=false > SDM_Bubble2D_Adv_AMR1.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_Bubble2D_Adv_AMR1 plt00050
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 7.4 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 11.1 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 27.8 |
