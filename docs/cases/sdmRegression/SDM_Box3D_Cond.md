# SDM_Box3D_Cond

Box tests, ERF test `SDM_Box3D_Cond` at commit `5a8145e3f82c`.

A three-dimensional periodic box of 0.8 m side (8^3 cells) holds one NaCl super-droplet per cell (number density 1e7 m^-3) in a moist environment (`prob.qt_init = 0.02`). Particle motion, gravity and coalescence are off, and phase change runs for 10 steps of 2e-4 s.

- Processes: condensation.
- Compared: Plotfile plt00010 against the machine's gold file with fcompare (relative tolerance 2e-12, absolute tolerance 3e-13).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Box3D_Cond/SDM_Box3D_Cond.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Box3D_Cond/SDM_Box3D_Cond.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Box3D_Cond.i erf.vert_implicit=false > SDM_Box3D_Cond.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 2e-12 --abs_tol 3e-13 SDM_Box3D_Cond plt00010
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 1.3 |
| Matrix | <span class="sdmv-green">pass</span> | 7.4 |
| Tuolumne | <span class="sdmv-green">pass</span> | 23.1 |
