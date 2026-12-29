# SDM_Box3D_Recycling

Box tests, ERF test `SDM_Box3D_Recycling` at commit `5a8145e3f82c`.

A three-dimensional 8 m x 8 m x 4 m box (8 x 8 x 4 cells) holds super-droplets with a water mass of 1e-3 kg that fall under gravity for 60 steps of 0.0025 s. Particle recycling is on (`super_droplets_moisture.recycle_particles = true`), and phase change and coalescence are off.

- Processes: sedimentation.
- Compared: Plotfile plt00060 against the machine's gold file with fcompare (relative tolerance 5e-13, absolute tolerance 1e-14). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Box3D_Recycling/SDM_Box3D_Recycling.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Box3D_Recycling/SDM_Box3D_Recycling.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Box3D_Recycling.i erf.vert_implicit=false > SDM_Box3D_Recycling.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 5e-13 --abs_tol 1e-14 SDM_Box3D_Recycling plt00060
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 3.2 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 8.0 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 25.5 |
