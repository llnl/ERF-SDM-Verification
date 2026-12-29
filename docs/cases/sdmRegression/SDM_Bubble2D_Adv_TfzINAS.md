# SDM_Bubble2D_Adv_TfzINAS

Bubble tests, ERF test `SDM_Bubble2D_Adv_TfzINAS` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km warm-bubble domain carries 8 super-droplets per cell with soil aerosol of exponentially distributed mass, which act as ice-nucleating particles. No time step is taken, so the test checks the initial state, including the sampled freezing temperatures.

- Processes: advection.
- Compared: Plotfile plt00000 against the machine's gold file with fcompare (relative tolerance 1e-14, absolute tolerance 1e-14). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble2D_Adv_TfzINAS/SDM_Bubble2D_Adv_TfzINAS.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble2D_Adv_TfzINAS/SDM_Bubble2D_Adv_TfzINAS.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble2D_Adv_TfzINAS.i erf.vert_implicit=false > SDM_Bubble2D_Adv_TfzINAS.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-14 --abs_tol 1e-14 SDM_Bubble2D_Adv_TfzINAS plt00000
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 2.0 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 7.2 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 21.5 |
