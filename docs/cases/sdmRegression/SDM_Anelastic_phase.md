# SDM_Anelastic_phase

Species diffusion and anelastic tests, ERF test `SDM_Anelastic_phase` at commit `5a8145e3f82c`.

The column is three-dimensional, 8 m x 4 m x 16 m with 1 m cells, with two vapor species and one super-droplet per cell, and uses `erf.compressibility_type=Anelastic`. Phase change with 2 substeps exchanges mass between vapor and particles while the vapor slab diffuses, over 160 steps of 0.0005 s.

- Processes: condensation, species diffusion.
- Compared: The check script requires conserved vapor plus particle mass of each species, mesh condensate equal to the particle projection and a particle water mass that falls below 90% of its initial value (relative tolerance 2e-11 in double precision and 2e-5 in single precision).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
python3.14 check_species_diffusion.py --exe=erf_exec --input=SDM_SpeciesDiffusion.i --reader-dir=Tools --case=phase --tolerance=2.e-11 --anelastic --mpi-exec=srun --mpi-numproc-flag=-n --mpi-preflags= --ranks=4
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 1.5 |
| Matrix | <span class="sdmv-green">pass</span> | 7.7 |
| Tuolumne | <span class="sdmv-green">pass</span> | 15.6 |
