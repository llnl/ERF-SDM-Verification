# SDM_RICO3D_InitSampling

Cloud cases, ERF test `SDM_RICO3D_InitSampling` at commit `5a8145e3f82c`.

A three-dimensional 12.8 km x 12.8 km x 4 km RICO domain (32 x 32 x 25 cells), periodic horizontally, initializes two log-normal NH4HSO4 aerosol modes (mean radii 30 nm and 140 nm, 4 super-droplets per cell each). No time step is taken, so the test checks the sampled initial state.

- Processes: condensation, coalescence, advection, sedimentation.
- Compared: Plotfile plt00000 against the machine's gold file with fcompare (relative tolerance 1e-14, absolute tolerance 2e-13). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_RICO3D_InitSampling/SDM_RICO3D_InitSampling.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_RICO3D_InitSampling/SDM_RICO3D_InitSampling.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_RICO3D_InitSampling.i erf.vert_implicit=false erf.input_sounding_file=input_sounding > SDM_RICO3D_InitSampling.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-14 --abs_tol 2e-13 SDM_RICO3D_InitSampling plt00000
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 2.0 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 7.1 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 21.7 |
