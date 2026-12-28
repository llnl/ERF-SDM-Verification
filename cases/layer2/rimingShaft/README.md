# rimingShaft

Riming of ice spheres (D = 2 mm, 916.8 kg m-3) that are injected at the top of a 1 km column at
-10 C and fall through a frozen, water-saturated cloud of 10 um droplets with 0.4, 0.7 and
1.0 g m-3 of liquid water. The collection efficiency, fall speeds, rime density and particle shape
follow ERF's ice microphysics, after Shima et al. (2020),
https://doi.org/10.5194/gmd-13-4107-2020. The mass ratio m/m0 of each super-droplet is compared
with the continuous-collection equation of one sphere at the same height, and the differences are
averaged in 20 m height bins. The collisions are sampled at random; with 400 droplet
super-droplets per bin and about 1700 collision steps per fall, the sampling noise of m/m0 is
below 0.005.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of liquid water contents, metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the sounding `input_sounding` |
| `input_sounding` | isothermal, water-saturated input sounding |
| `reduce.py` | binned difference of the ice mass ratio from the continuous-collection equation |
