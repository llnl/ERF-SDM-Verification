# SDM_SpeciesDiffusion_injection_phase

Species diffusion and anelastic tests, ERF test `SDM_SpeciesDiffusion_injection_phase` at commit `5a8145e3f82c`.

The deck is a three-dimensional 8 m x 4 m x 16 m column with 1 m cells, a sheared constant-density sounding, a slab of two vapor species (`water`, `agua`), one super-droplet per cell and Smagorinsky diffusion (`erf.Cs = 12`), run for 4 steps of 0.02 s with implicit moisture diffusion. Super-droplets are injected into a box inside the refined lower half or across its upper interface. The runs cover advection on and off and `split_merge_amr` on and off. Phase change is on, with `erf.Cs = 2`.

- Processes: condensation, species diffusion, injection, advection.
- Compared: The check script requires every particle on its finest level, conserved mass including the injected amount and agreement of the mesh condensate with the particle masses, with active phase change (relative tolerance 2e-11 in double precision and 2e-5 in single precision).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
python3.14 check_species_diffusion.py --exe=erf_exec --input=SDM_SpeciesDiffusion.i --reader-dir=Tools --case=injection_phase --tolerance=2.e-11 --mpi-exec=srun --mpi-numproc-flag=-n --mpi-preflags= --ranks=4
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 12.2 |
| Matrix | <span class="sdmv-green">pass</span> | 55.7 |
| Tuolumne | <span class="sdmv-green">pass</span> | 86.0 |
