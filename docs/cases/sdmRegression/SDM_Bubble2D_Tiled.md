# SDM_Bubble2D_Tiled

Bubble tests, ERF test `SDM_Bubble2D_Tiled` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km domain (100 x 50 cells in x and z, 4 cells in y) with a warm bubble carries NaCl super-droplets, one per cell, advected by the flow without gravity, phase change or coalescence for 50 steps of 0.5 s. The deck of SDM\_Bubble2D\_Adv is run with MFIter tiling forced on (`fabarray.mfiter_tile_size=8 8 8`).

- Processes: advection.
- Compared: Plotfile plt00050 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble2D_Tiled/SDM_Bubble2D_Tiled.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble2D_Tiled/SDM_Bubble2D_Tiled.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble2D_Tiled.i erf.vert_implicit=false fabarray.mfiter_tile_size=8 8 8 > SDM_Bubble2D_Tiled.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_Bubble2D_Tiled plt00050
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 5.8 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 8.2 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 24.0 |
