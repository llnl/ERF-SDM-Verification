# SDM_MeltingLayer

Column tests, ERF test `SDM_MeltingLayer` at commit `5a8145e3f82c`.

A three-dimensional 800 m column (80 levels) is horizontally periodic on 8 x 8 cells of 20 m, with the air state held fixed (`kinematic_mode`). Low-density ice flakes of 10 mm diameter are injected at the top, at 0 C, and fall into air that warms to +4.8 C at the surface. The 300 steps of 0.5 s exercise melting and the terminal velocity of mixed ice-water particles.

- Processes: melting, sedimentation, injection.
- Compared: Plotfile plt00300 against the machine's gold file with fcompare (relative tolerance 1e-12, absolute tolerance 1e-12).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_MeltingLayer/SDM_MeltingLayer.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_MeltingLayer/SDM_MeltingLayer.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
erf_exec SDM_MeltingLayer.i erf.vert_implicit=false erf.input_sounding_file=input_sounding > SDM_MeltingLayer.log
amrex_fcompare --abort_if_not_all_found --allow_diff_grids --rel_tol 1e-12 --abs_tol 1e-12 SDM_MeltingLayer plt00300
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-orange">gold diff</span> | 8.3 |
| Matrix | <span class="sdmv-orange">gold diff</span> | 16.1 |
| Tuolumne | <span class="sdmv-orange">gold diff</span> | 36.0 |
