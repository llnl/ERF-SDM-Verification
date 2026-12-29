# SDM_Bubble2D_WoA

Bubble tests, ERF test `SDM_Bubble2D_WoA` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km domain (100 x 50 cells in x and z, 4 cells in y) with a warm bubble carries NaCl super-droplets, one per cell, advected by the flow without gravity, phase change or coalescence for 50 steps of 0.5 s. The mesh is terrain-fitted (`erf.terrain_type = StaticFittedMesh`, `prob.custom_terrain_type = WoA`), which exercises the particle vertical-coordinate conversion.

- Processes: advection.
- Compared: Plotfile plt00050 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble2D_WoA/SDM_Bubble2D_WoA.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble2D_WoA/SDM_Bubble2D_WoA.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble2D_WoA.i erf.vert_implicit=false > SDM_Bubble2D_WoA.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_Bubble2D_WoA plt00050
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 6.0 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 8.3 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 24.7 |
