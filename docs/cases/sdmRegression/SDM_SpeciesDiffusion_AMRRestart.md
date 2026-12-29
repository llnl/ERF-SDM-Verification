# SDM_SpeciesDiffusion_AMRRestart

Species diffusion and anelastic tests, ERF test `SDM_SpeciesDiffusion_AMRRestart` at commit `5a8145e3f82c`.

The deck is a three-dimensional 8 m x 4 m x 16 m column with 1 m cells, a sheared constant-density sounding, a slab of two vapor species (`water`, `agua`), one super-droplet per cell and Smagorinsky diffusion (`erf.Cs = 12`), run for 4 steps of 0.02 s with implicit moisture diffusion. One refined level (ratio 2) covers the lower half of the column, with `erf.regrid_int = 1`. The run restarts from the step 2 checkpoint and continues to step 4.

- Processes: species diffusion, restart, regridding.
- Compared: The plotfile of the restarted run at step 4 against that of the uninterrupted run with fcompare (relative tolerance 2e-11, absolute tolerance 2e-14 in double precision).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
cmake -DNRANKS=4 -DTEST_EXE=erf_exec -DCONFIG=Release -DINPUT=SDM_SpeciesDiffusion.i -DWORKING_DIRECTORY=SDM_SpeciesDiffusion_AMRRestart -DFCOMPARE=amrex_fcompare -DSTEP_CHK=2 -DSTEP_END=4 -DRTOL=2.e-11 -DATOL=2.e-14 -DRUN_TIMEOUT=600 '-DCOMMON_OPTIONS=erf.input_sounding_file=input_sounding amr.max_level=1 amr.ref_ratio=2 erf.refinement_indicators=box1 erf.box1.max_level=1 erf.box1.in_box_lo=0 0 0 erf.box1.in_box_hi=8 4 8 erf.regrid_int=1' -DRESTART_OPTIONS= -DALLOW_DIFF_GRIDS=FALSE -DREQUIRE_LEVEL0_REMAKE=FALSE -DCHK_NRANKS= -DRESTART_NRANKS= -DDATALOG= -DDATALOG_SIGDIGITS= -DPLT2DFILE= -DCHK_OPTIONS= -DCHK_LEG_END= -DBNDRY_PLANES_DIR= -DBNDRY_PLANES_FIRST_STEP= -DBNDRY_PLANES_STALE=FALSE -DBNDRY_PLANES_STEPS= -DBNDRY_PLANES_CUT_NEWLINE=FALSE -DBNDRY_PLANES_EARLY_STOP=FALSE -DBNDRY_PLANES_READ_INPUT= -DCHECKER= -DCHECK_MODE= -DCHECKER_LOG= -P RunRestartParity.cmake
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 3.5 |
| Matrix | <span class="sdmv-green">pass</span> | 19.4 |
| Tuolumne | <span class="sdmv-green">pass</span> | 52.7 |
