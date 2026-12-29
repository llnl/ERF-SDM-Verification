# SDM_Box3D_IceFrzDep

Box tests, ERF test `SDM_Box3D_IceFrzDep` at commit `5a8145e3f82c`.

A three-dimensional box of 0.04 m side (4^3 cells), periodic in x and y, holds one super-droplet per cell with 1e-14 kg of water in a cold environment (`prob.theta_pert = -60`). Phase change runs for 10 steps of 1e-5 s without particle motion or coalescence.

- Processes: freezing, deposition.
- Compared: Plotfile plt00010 against the machine's gold file with fcompare (relative tolerance 1e-14, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Box3D_IceFrzDep/SDM_Box3D_IceFrzDep.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Box3D_IceFrzDep/SDM_Box3D_IceFrzDep.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Box3D_IceFrzDep.i erf.vert_implicit=false > SDM_Box3D_IceFrzDep.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-14 --abs_tol 1e-12 SDM_Box3D_IceFrzDep plt00010
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 1.2 |
| Matrix | <span class="sdmv-green">pass</span> | 7.4 |
| Tuolumne | <span class="sdmv-green">pass</span> | 21.9 |
