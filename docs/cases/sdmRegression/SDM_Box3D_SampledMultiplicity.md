# SDM_Box3D_SampledMultiplicity

Statistical checks, ERF test `SDM_Box3D_SampledMultiplicity` at commit `5a8145e3f82c`.

A three-dimensional 400 m box (8^3 cells) initializes two super-droplet modes with 128 super-droplets per cell each and `multiplicity_type = sampled`: a soil core with a coating of NH4HSO4 (two log-normal aerosols), and exponentially distributed water on a constant aerosol mass. No time step is taken, so the test checks the initialization; coalescence is left at its default (on).

- Processes: coalescence.
- Compared: The check script requires the weighted mean (0.05) and standard deviation (5%) of the logarithm of each sampled component to match its distribution, uncorrelated core and coating (0.05) and the number density of each mode.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_Box3D_SampledMultiplicity/SDM_Box3D_SampledMultiplicity.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_Box3D_SampledMultiplicity/SDM_Box3D_SampledMultiplicity.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
rm -rf plt0*
erf_exec SDM_Box3D_SampledMultiplicity.i > SDM_Box3D_SampledMultiplicity.log 2>&1 || ( tail -n 40 SDM_Box3D_SampledMultiplicity.log
false ) )
python3.14 check_sampled_multiplicity.py SDM_Box3D_SampledMultiplicity.i plt00000
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 1.0 |
| Matrix | <span class="sdmv-green">pass</span> | 5.4 |
| Tuolumne | <span class="sdmv-green">pass</span> | 13.5 |
