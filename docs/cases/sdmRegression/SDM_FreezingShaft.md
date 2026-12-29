# SDM_FreezingShaft

Column tests, ERF test `SDM_FreezingShaft` at commit `5a8145e3f82c`.

A three-dimensional 4 km column (100 levels) is horizontally periodic on 8 x 8 cells of 20 m, with the air state held fixed (`kinematic_mode`). Supercooled droplets of 20 um diameter, each with a soil ice-nucleating particle, lie in air that cools from -8 C to -40 C with height. One step of 0.5 s freezes each droplet whose sampled INAS freezing temperature exceeds the local temperature.

- Processes: freezing.
- Compared: Plotfile plt00001 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_FreezingShaft/SDM_FreezingShaft.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_FreezingShaft/SDM_FreezingShaft.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_FreezingShaft.i erf.vert_implicit=false erf.input_sounding_file=input_sounding > SDM_FreezingShaft.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_FreezingShaft plt00001
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 3.2 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 7.4 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 19.7 |
