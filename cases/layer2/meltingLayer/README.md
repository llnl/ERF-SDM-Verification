# meltingLayer

Snowflakes (spheres of 20 kg m-3, diameter 5 or 10 mm) are injected at the top of an 800 m column
that is at 0 C there and warms downward at 0.6 or 1 K per 100 m, at 90, 95 or 100 % relative
humidity over water, with a frozen environment. The melt rate of Seifert and Beheng (2006, Eq. 72),
https://doi.org/10.1007/s00703-005-0112-4, and the fall speed of the wet flake, weighted between
ice and raindrop after Frick et al. (2013), follow ERF's ice microphysics. The ice mass fraction of
each super-droplet minus the melt equation integrated for one flake down to its height is averaged
in 20 m bins of depth below the 0 C level. A correct run is within 0.004 of the equation (forward
Euler at 0.5 s).

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of flake sizes, humidities and lapse rates, metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the soundings `sounding_RH*_L*` |
| `sounding_RH*_L*` | input soundings, one per humidity and lapse rate |
| `reduce.py` | binned ice mass fraction against the melt equation |
