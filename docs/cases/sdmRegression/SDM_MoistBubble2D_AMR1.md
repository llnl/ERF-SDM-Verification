# SDM_MoistBubble2D_AMR1

Bubble tests, ERF test `SDM_MoistBubble2D_AMR1` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km moist warm-bubble domain (50 x 25 base cells, 8 NaCl super-droplets per cell) has one refined level that follows cloud water (`qc_refine`). It runs 20 steps of 0.5 s with condensation, particle advection and sedimentation, two-way coupling between levels, and no coalescence or cold processes.

- Processes: condensation, advection, sedimentation, regridding.
- Compared: Plotfile plt00020 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_MoistBubble2D_AMR1/SDM_MoistBubble2D_AMR1.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_MoistBubble2D_AMR1/SDM_MoistBubble2D_AMR1.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_MoistBubble2D_AMR1.i erf.vert_implicit=false > SDM_MoistBubble2D_AMR1.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_MoistBubble2D_AMR1 plt00020
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 2.0 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 8.4 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 26.1 |
