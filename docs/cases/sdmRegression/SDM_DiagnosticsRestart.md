# SDM_DiagnosticsRestart

Species diffusion and anelastic tests, ERF test `SDM_DiagnosticsRestart` at commit `5a8145e3f82c`.

The species diffusion column runs 6 steps with phase change, with diagnostics and plotfiles every 2 steps, and is restarted from the checkpoints at steps 2 and 3. The test exercises the step and time labels of the super-droplet diagnostics.

- Processes: condensation, species diffusion, restart.
- Compared: The check script requires the expected set of g(ln R) files, restarted values equal to those of the uninterrupted run (relative 1e-5) and, in builds that write binned distributions, their time and step equal to those of the plotfile.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_SpeciesDiffusion/SDM_SpeciesDiffusion.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
python3.14 check_diagnostics_restart.py --exe=erf_exec --input=SDM_SpeciesDiffusion.i --mpi-exec=srun --mpi-numproc-flag=-n --mpi-preflags= --ranks=4
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 4.0 |
| Matrix | <span class="sdmv-green">pass</span> | 20.3 |
| Tuolumne | <span class="sdmv-green">pass</span> | 38.7 |
