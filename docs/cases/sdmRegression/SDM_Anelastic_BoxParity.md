# SDM_Anelastic_BoxParity

Species diffusion and anelastic tests, ERF test `SDM_Anelastic_BoxParity` at commit `5a8145e3f82c`.

The column is three-dimensional, 8 m x 4 m x 16 m with 1 m cells, with two vapor species and one super-droplet per cell, and uses `erf.compressibility_type=Anelastic`. Phase change with 2 substeps and an initial relaxation of 0.02 s is on, with `erf.c_p = 1200` and `erf.Cs = 2`. The same 4-step case runs on a single box on one rank and on boxes split with `amr.max_grid_size_x=4`.

- Processes: condensation, species diffusion.
- Compared: The step 4 plotfiles of the single-box and split-box runs against each other with fcompare (relative tolerance 2e-11, absolute tolerance 2e-14 in double precision); no gold file.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
cmake -DNRANKS=4 -DTEST_EXE=erf_exec -DCONFIG=Release -DINPUT=SDM_SpeciesDiffusion.i -DWORKING_DIRECTORY=SDM_Anelastic_BoxParity -DFCOMPARE=amrex_fcompare -DPLTFILE=plt00004 -DRTOL=2.e-11 -DATOL=2.e-14 '-DCOMMON_OPTIONS=erf.input_sounding_file=input_sounding erf.c_p=1200 erf.Cs=2 super_droplets_moisture.include_phase_change=true super_droplets_moisture.num_substeps_phase_change=2 super_droplets_moisture.initial_phase_change_relaxation=true super_droplets_moisture.initial_phase_change_relaxation_time=0.02 erf.compressibility_type=Anelastic' -DREFERENCE_OPTIONS=amr.max_grid_size=32 -DSPLIT_OPTIONS=amr.max_grid_size_x=4 -DDATALOG= -DDATALOG_SIGDIGITS= -P RunBoxParity.cmake
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 1.8 |
| Matrix | <span class="sdmv-green">pass</span> | 10.3 |
| Tuolumne | <span class="sdmv-green">pass</span> | 31.3 |
