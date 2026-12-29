# SDM_RICO3D

Cloud cases, ERF test `SDM_RICO3D` at commit `5a8145e3f82c`.

A three-dimensional 12.8 km x 12.8 km x 4 km RICO domain (32 x 32 x 25 cells), periodic horizontally, uses the `rico` surface layer, Smagorinsky diffusion, subsidence and large-scale forcing. NH4HSO4 super-droplets undergo phase change, Hall coalescence, advection and sedimentation for 10 steps of 2.5 s.

- Processes: condensation, coalescence, advection, sedimentation.
- Compared: Plotfile plt00010 against the machine's gold file with fcompare (relative tolerance 5e-13, absolute tolerance 5e-13).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_RICO3D/SDM_RICO3D.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_RICO3D/SDM_RICO3D.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_RICO3D.i erf.vert_implicit=false erf.input_sounding_file=input_sounding > SDM_RICO3D.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 5e-13 --abs_tol 5e-13 SDM_RICO3D plt00010
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 2.5 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 7.4 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 21.3 |
