# SDM_SpeciesDiffusion_BoxParity

Species diffusion and anelastic tests, ERF test `SDM_SpeciesDiffusion_BoxParity` at commit `5a8145e3f82c`.

The deck is a three-dimensional 8 m x 4 m x 16 m column with 1 m cells, a sheared constant-density sounding, a slab of two vapor species (`water`, `agua`), one super-droplet per cell and Smagorinsky diffusion (`erf.Cs = 12`), run for 4 steps of 0.02 s with implicit moisture diffusion. It runs on a single box on one rank and on boxes split with `amr.max_grid_size_x=4`.

- Processes: species diffusion.
- Compared: The step 4 plotfiles of the single-box and split-box runs against each other with fcompare (relative tolerance 2e-11, absolute tolerance 2e-14 in double precision); no gold file.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
cmake -DNRANKS=4 -DTEST_EXE=erf_exec -DCONFIG=Release -DINPUT=SDM_SpeciesDiffusion.i -DWORKING_DIRECTORY=SDM_SpeciesDiffusion_BoxParity -DFCOMPARE=amrex_fcompare -DPLTFILE=plt00004 -DRTOL=2.e-11 -DATOL=2.e-14 -DCOMMON_OPTIONS=erf.input_sounding_file=input_sounding -DREFERENCE_OPTIONS=amr.max_grid_size=32 -DSPLIT_OPTIONS=amr.max_grid_size_x=4 -DDATALOG= -DDATALOG_SIGDIGITS= -P RunBoxParity.cmake
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 1.9 |
| Matrix | <span class="sdmv-green">pass</span> | 10.5 |
| Tuolumne | <span class="sdmv-green">pass</span> | 31.5 |
