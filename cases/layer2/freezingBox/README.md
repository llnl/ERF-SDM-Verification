# freezingBox

Immersion freezing in isothermal boxes against the INAS curve.

Described in the guide: `docs/cases/freezingBox.md`.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of temperatures, metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the isothermal, saturated soundings `sounding_T*` |
| `sounding_T*` | input soundings, one per scan temperature |
| `reduce.py` | frozen fraction against the INAS curve |
