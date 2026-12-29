# SDM_Bubble3D_Adv

Bubble tests, ERF test `SDM_Bubble3D_Adv` at commit `5a8145e3f82c`.

A three-dimensional 9.6 km x 9.6 km x 4.8 km closed domain (48 x 48 x 24 base cells) with a 100 K warm bubble carries 4 NaCl super-droplets per cell inside a 480 m radius sphere, advected without gravity, phase change or coalescence for 20 steps of 1 s.

- Processes: advection.
- Compared: Plotfile plt00020 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Bubble3D_Adv/SDM_Bubble3D_Adv.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Bubble3D_Adv/SDM_Bubble3D_Adv.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_Bubble3D_Adv.i erf.vert_implicit=false > SDM_Bubble3D_Adv.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_Bubble3D_Adv plt00020
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 2.0 |
| Matrix | <span class="sdmv-green">pass</span> | 7.8 |
| Tuolumne | <span class="sdmv-green">pass</span> | 23.9 |
