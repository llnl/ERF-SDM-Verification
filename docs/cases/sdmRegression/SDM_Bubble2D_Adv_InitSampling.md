# SDM_Bubble2D_Adv_InitSampling

Bubble tests, ERF test `SDM_Bubble2D_Adv_InitSampling` at commit `5a8145e3f82c`.

A two-dimensional 20 km x 10 km domain (100 x 50 cells in x and z, 4 cells in y) with a warm bubble carries NaCl super-droplets, 8 per cell, with the aerosol mass drawn from an exponential distribution (`mass_exponential`). No time step is taken, so the test checks the sampled initial state.

- Processes: advection.
- Compared: Plotfile plt00000 against the machine's gold file with fcompare (relative tolerance 1e-14, absolute tolerance 1e-14). Where the gold file is not enabled, the test only has to run to completion.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble2D_Adv_InitSampling/SDM_Bubble2D_Adv_InitSampling.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble2D_Adv_InitSampling/SDM_Bubble2D_Adv_InitSampling.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble2D_Adv_InitSampling.i erf.vert_implicit=false > SDM_Bubble2D_Adv_InitSampling.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-14 --abs_tol 1e-14 SDM_Bubble2D_Adv_InitSampling plt00000
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 3.1 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 7.0 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 20.7 |
