# sublimationShaft

Sublimation of falling ice spheres against the diffusion equation.

Described in the guide: `docs/cases/sublimationShaft.md`.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of humidities, metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the isothermal soundings `sounding_RH*` |
| `sounding_RH*` | input soundings, one per humidity |
| `reduce.py` | binned ice mass fraction against the diffusion equation |
