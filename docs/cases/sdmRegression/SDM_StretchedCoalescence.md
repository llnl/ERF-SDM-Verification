# SDM_StretchedCoalescence

Statistical checks, ERF test `SDM_StretchedCoalescence` at commit `5a8145e3f82c`.

A three-dimensional 200 m x 200 m x 800 m column (4 x 4 x 8 cells) on a stretched mesh with four 50 m layers below four 150 m layers holds 128 super-droplets per cell. Golovin coalescence runs for 300 steps of 1 s without advection or phase change.

- Processes: coalescence.
- Compared: The check script requires the specified initial number density and a conserved liquid volume fraction in each layer, and a number decay rate within 10% of the Golovin rate for the thin and for the thick layers.
- MPI ranks: 4.
- Input deck: [`Tests/test_files/SDM_StretchedCoalescence/SDM_StretchedCoalescence.i`](https://github.com/erf-model/ERF/blob/5a8145e3f82c7cd00111ba89fc6949077e6d5ed5/Tests/test_files/SDM_StretchedCoalescence/SDM_StretchedCoalescence.i).

## Command

As CTest runs it, without the MPI launcher and with paths shortened to file names:

```text
rm -rf plt0*
erf_exec SDM_StretchedCoalescence.i > SDM_StretchedCoalescence.log 2>&1 || ( tail -n 40 SDM_StretchedCoalescence.log
false ) )
python3.14 check_stretched_coalescence.py SDM_StretchedCoalescence.i plt00000 plt00300
```

## Results, cycle `20261228-5a8145e3-2`

| Machine | Result | Run time (s) |
|---|---|---|
| Dane | <span class="sdmv-green">pass</span> | 1.9 |
| Matrix | <span class="sdmv-green">pass</span> | 8.6 |
| Tuolumne | <span class="sdmv-green">pass</span> | 17.2 |
