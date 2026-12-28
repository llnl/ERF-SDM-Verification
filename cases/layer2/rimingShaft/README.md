# rimingShaft

Riming of ice spheres falling through supercooled droplets against continuous collection.

Described in the guide: `docs/cases/rimingShaft.md`.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of liquid water contents, metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the sounding `input_sounding` |
| `input_sounding` | isothermal, water-saturated input sounding |
| `reduce.py` | binned difference of the ice mass ratio from the continuous-collection equation |
