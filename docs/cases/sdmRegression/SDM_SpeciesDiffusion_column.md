# SDM_SpeciesDiffusion_column

Species diffusion and anelastic tests, ERF test `SDM_SpeciesDiffusion_column` at commit `5a8145e3f82c`.

The deck is a three-dimensional 8 m x 4 m x 16 m column with 1 m cells, a sheared constant-density sounding, a slab of two vapor species (`water`, `agua`), one super-droplet per cell and Smagorinsky diffusion (`erf.Cs = 12`), run for 4 steps of 0.02 s with implicit moisture diffusion. The result is compared with a well-resolved explicit run of 160 steps of 0.0005 s.

- Processes: species diffusion.
- Compared: The check script requires conserved species mass, a diffusing vapor slab, unchanged particle condensate and a vapor L2 norm within 8% of the explicit run (relative tolerance 2e-11 in double precision and 2e-5 in single precision).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
python3.14 check_species_diffusion.py --exe=erf_exec --input=SDM_SpeciesDiffusion.i --reader-dir=Tools --case=column --tolerance=2.e-11 --mpi-exec=srun --mpi-numproc-flag=-n --mpi-preflags= --ranks=4
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 3.2 |
| Matrix | <span class="sdmv-green">pass</span> | 16.6 |
| Tuolumne | <span class="sdmv-green">pass</span> | 33.0 |
