# iceShaft

Sedimentation, deposition and aggregation of ice falling through a 1D column, four process levels, against the baseline ensemble.

Described in the guide: `docs/cases/iceShaft.md`.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, members and metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the sounding `input_sounding` |
| `input_sounding` | three-zone input sounding |
| `reduce.py` | steady ice profiles of each process level, spectra and environment of one member |
| `plot.py` | time-height plots of the ice mass density of each process level, one member |
