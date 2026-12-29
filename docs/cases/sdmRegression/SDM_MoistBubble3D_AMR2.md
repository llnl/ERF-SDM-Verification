# SDM_MoistBubble3D_AMR2

Bubble tests, ERF test `SDM_MoistBubble3D_AMR2` at commit `5a8145e3f82c`.

A three-dimensional 9.6 km x 9.6 km x 4.8 km moist warm-bubble domain (48 x 48 x 24 base cells, 4 NaCl super-droplets per cell) has two refined levels that follow cloud water. It runs 20 steps of 1 s with condensation, particle advection and sedimentation, two-way coupling between levels, and no coalescence or cold processes.

- Processes: condensation, advection, sedimentation, regridding.
- Compared: Plotfile plt00020 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_MoistBubble3D_AMR2/SDM_MoistBubble3D_AMR2.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_MoistBubble3D_AMR2/SDM_MoistBubble3D_AMR2.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_MoistBubble3D_AMR2.i erf.vert_implicit=false > SDM_MoistBubble3D_AMR2.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_MoistBubble3D_AMR2 plt00020
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 20.8 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 9.3 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 26.3 |
