# iceAggregationBox

Aggregation of ice super-particles by differential sedimentation in a well-mixed box of `10^6 m^3`,
with no deposition, melting or flow: the box test of Brdar and Seifert (2018), Sec. 2.4.1,
https://doi.org/10.1002/2017MS001167. The initial ice has an exponential mass distribution, an
apparent density of 100 kg m-3 and 8192 super-droplets of constant multiplicity, in a fast regime
(1 g m-3, `8.4e5 m-3`, to 15000 s) and a slow regime (0.01 g m-3, `2e5 m-3`, to 300000 s). The
aggregation efficiency is the constant 0.1, so the times are longer than in the box test. The case
has no analytic solution: the ice mass-density spectra and the number ratios are compared with the
baseline ensemble, and the ice mass is conserved.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, members, the two regimes and the metrics |
| `inputs` | ERF input deck (fast regime) |
| `reduce.py` | ice spectra and number and mass ratios of one member |
