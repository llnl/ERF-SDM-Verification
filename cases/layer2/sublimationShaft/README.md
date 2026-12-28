# sublimationShaft

Sublimation of ice spheres (D = 0.35 mm, 916.8 kg m-3) that are injected at the top of a 1 km
column at -15 C and fall through air at 75, 82 and 90 % relative humidity over ice, with a frozen
environment. The terminal velocity (Boehm) and the diffusional mass rate with capacitance and
ventilation follow ERF's ice microphysics, after Shima et al. (2020),
https://doi.org/10.5194/gmd-13-4107-2020. The mean ice mass fraction of the super-droplets in
20 m height bins is compared with the same equations integrated for one sphere.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of humidities, metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the isothermal soundings `sounding_RH*` |
| `sounding_RH*` | input soundings, one per humidity |
| `reduce.py` | binned ice mass fraction against the diffusion equation |
