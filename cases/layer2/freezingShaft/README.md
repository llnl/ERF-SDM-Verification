# freezingShaft

Immersion freezing in a water-saturated column that cools from -8 C at the ground by 8 K per km,
with a frozen environment. Droplets of 10 um radius, each with an equal insoluble INP (soil,
surface area 2.3e-10 m^2), are injected at the bottom and rise at a prescribed 2 m/s; each freezes
where the local temperature reaches the freezing temperature that ERF samples from the INAS curve
of Niemand et al. (2012), https://doi.org/10.1175/JAS-D-11-0249.1. The frozen fraction of the
super-droplets in 100 m height bins between 200 and 2800 m is compared with
f(T) = 1 - exp(-A n_s(T)) at their temperatures; with 8000 super-droplets per bin the standard
deviation of the binomial noise is at most 0.006.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, members, metric |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the saturated sounding `input_sounding` |
| `input_sounding` | input sounding of the column |
| `reduce.py` | binned frozen fraction against the INAS curve |
