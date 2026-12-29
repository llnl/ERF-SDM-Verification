# SDM_MultiSpecies_Bubble2D

Bubble tests, ERF test `SDM_MultiSpecies_Bubble2D` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km moist warm-bubble domain (100 x 50 cells) carries super-droplets with two additional condensable species, `water` and `agua`, and NaCl aerosol. One step of 0.5 s runs with phase change, Hall coalescence, advection and sedimentation.

- Processes: condensation, coalescence, advection, sedimentation.
- Compared: Plotfile plt00001 against the machine's gold file with fcompare (relative tolerance 5e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_MultiSpecies_Bubble2D/SDM_MultiSpecies_Bubble2D.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_MultiSpecies_Bubble2D/SDM_MultiSpecies_Bubble2D.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_MultiSpecies_Bubble2D.i erf.vert_implicit=false > SDM_MultiSpecies_Bubble2D.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 5e-12 --abs_tol 1e-12 SDM_MultiSpecies_Bubble2D plt00001
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 1.6 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 7.3 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 24.0 |
