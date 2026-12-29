# SDM_SpeciesDiffusion_initialization

Species diffusion and anelastic tests, ERF test `SDM_SpeciesDiffusion_initialization` at commit `5a8145e3f82c`.

The deck is a three-dimensional 8 m x 4 m x 16 m column with two vapor species and one super-droplet per cell. It takes no time step and repeats the initialization with and without a refined level, with and without `split_merge_amr`, and with and without the initial phase relaxation.

- Processes: condensation.
- Compared: The check script requires conserved species mass, agreement of the mesh condensate with the particle masses, evaporation and latent cooling on every level under relaxation, and an initial checkpoint independent of plot output (relative tolerance 2e-11 in double precision and 2e-5 in single precision).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
python3.14 check_species_diffusion.py --exe=erf_exec --input=SDM_SpeciesDiffusion.i --reader-dir=Tools --case=initialization --tolerance=2.e-11 --mpi-exec=srun --mpi-numproc-flag=-n --mpi-preflags= --ranks=4
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 13.5 |
| Matrix | <span class="sdmv-green">pass</span> | 88.2 |
| Tuolumne | <span class="sdmv-green">pass</span> | 127.0 |
