# freezingBox

Immersion freezing in isothermal, water-saturated boxes at ten temperatures from -14 C to
-32 C. Every droplet carries an equal insoluble INP (soil, surface area 2.3e-10 m^2), and ERF
samples its freezing temperature from the INAS curve of Niemand et al. (2012),
https://doi.org/10.1175/JAS-D-11-0249.1. The frozen fraction of each box is compared with
f(T) = 1 - exp(-A n_s(T)) at the box temperature; with 25600 super-droplets per box the binomial
noise is at most 0.003.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of temperatures, metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the isothermal, saturated soundings `sounding_T*` |
| `sounding_T*` | input soundings, one per scan temperature |
| `reduce.py` | frozen fraction against the INAS curve |
