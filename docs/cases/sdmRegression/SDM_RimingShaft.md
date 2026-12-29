# SDM_RimingShaft

Column tests, ERF test `SDM_RimingShaft` at commit `5a8145e3f82c`.

A three-dimensional 1 km column (100 levels) is horizontally periodic on 8 x 8 cells of 20 m, with the air state held fixed (`kinematic_mode`). Solid ice spheres of 2 mm diameter are injected at the top and fall through a supercooled cloud of 10 um radius droplets at -10 C, growing by collection for 400 steps of 0.25 s with phase change off.

- Processes: riming, coalescence, sedimentation, injection.
- Compared: Plotfile plt00400 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_RimingShaft/SDM_RimingShaft.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_RimingShaft/SDM_RimingShaft.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_RimingShaft.i erf.vert_implicit=false erf.input_sounding_file=input_sounding > SDM_RimingShaft.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_RimingShaft plt00400
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 12.7 |
| Matrix | <span class="sdmv-grey">not run</span> | - |
| Tuolumne | <span class="sdmv-grey">not run</span> | - |
