# iceShaft

Ice with an exponential mass distribution (mean 1e-9 kg, apparent density 100 kg m-3, 1000 m-3 s-1)
is injected at the top of a 5 km column and falls through a frozen environment: 2 % supersaturated
over ice above 2 km, saturated over water at 1-2 km and subsaturated below, where the ice sublimates.
The ice grows by vapour deposition, aggregation (collection efficiency 1) and riming on a reservoir
of 20 um droplets (0.3 g m-3) set once at 1-2 km, after Sec. 2.4.2 of Brdar and Seifert (2018),
https://doi.org/10.1002/2017MS001167. The case has no analytic solution: profiles, ice mass spectra
and the liquid water path are compared with the baseline ensemble. The ice profiles and spectra are
means over 12000-18000 s, the rime mass over 6000-12000 s.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, members and metrics |
| `inputs` | ERF input deck |
| `makeSoundings.py` | writes the sounding `input_sounding` |
| `input_sounding` | three-zone input sounding |
| `reduce.py` | ice profiles and spectra, rime mass and liquid water path of one run |
