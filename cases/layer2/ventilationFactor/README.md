# ventilationFactor

Evaporation of equal drops of seven radii (20 um to 5 mm) in a dry periodic box, with and
without ventilation (phase change only). The change of R^2 with ventilation divided by the
change without it is the ventilation factor at that radius; it is compared with the fit formula
f_v = min(1 + x1 x2 / (x1 + x2), 20), x_k = alpha_k R^beta_k, with ERF's default coefficients.
Each member runs the fourteen points of the sweep in `case.yaml`.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the sweep of radii and ventilation, metrics |
| `inputs` | ERF input deck |
| `reduce.py` | measured ventilation factor against the fit formula |
