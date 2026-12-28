# meltingLayer

Snowflakes melting in a warming layer against the melt-rate equation.

Described in the guide: `docs/cases/meltingLayer.md`.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of flake sizes, humidities and lapse rates, metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the soundings `sounding_RH*_L*` |
| `sounding_RH*_L*` | input soundings, one per humidity and lapse rate |
| `reduce.py` | binned ice mass fraction against the melt equation |
