# SDM_Anelastic_regrid_splitmerge

Species diffusion and anelastic tests, ERF test `SDM_Anelastic_regrid_splitmerge` at commit `5a8145e3f82c`.

The column is three-dimensional, 8 m x 4 m x 16 m with 1 m cells, with two vapor species and one super-droplet per cell, and uses `erf.compressibility_type=Anelastic`. A refined region in the lower half of the column is removed and a region in the upper half is created during 160 steps of 0.0005 s, with `erf.regrid_int = 1` and `super_droplets_moisture.split_merge_amr = true`.

- Processes: species diffusion, regridding.
- Compared: The check script requires a fine level that disappears and reappears elsewhere, conserved vapor plus particle mass and unchanged particle species mass (relative tolerance 2e-11 in double precision and 2e-5 in single precision).
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
python3.14 check_species_diffusion.py --exe=erf_exec --input=SDM_SpeciesDiffusion.i --reader-dir=Tools --case=regrid_splitmerge --tolerance=2.e-11 --anelastic --mpi-exec=srun --mpi-numproc-flag=-n --mpi-preflags= --ranks=4
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 3.2 |
| Matrix | <span class="sdmv-green">pass</span> | 11.5 |
| Tuolumne | <span class="sdmv-green">pass</span> | 22.2 |
