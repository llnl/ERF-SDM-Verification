# freezingShaft

Immersion freezing of droplets rising through a cooling column against the INAS curve.

Described in the guide: `docs/cases/freezingShaft.md`.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, members, metric |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the saturated sounding `input_sounding` |
| `input_sounding` | input sounding of the column |
| `reduce.py` | binned frozen fraction against the INAS curve |
