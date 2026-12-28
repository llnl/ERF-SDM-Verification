# coalescenceGolovin

Golovin-kernel coalescence (kernel `b (x + y)` on drop volumes, `b = 1500 s-1`) in 32
independent well-mixed boxes of `10^6 m^3`, each with 8192 super-droplets of constant
multiplicity, from an exponential distribution (`R0 = 30.531 um`, `N0 = 2^23 m-3`, 1 g m-3), to
3600 s. The setup is Fig. 2 of Shima et al. (2009), https://doi.org/10.1002/qj.441.

The spectra are compared with the analytic solution of Golovin (1963), smoothed with the Gaussian
kernel in ln R that ERF uses for its spectrum diagnostic, and with the baseline ensemble. The
number ratios `N(t) / N(0) = exp(-b N0 x0 t)` are compared with the analytic values, and the
droplet mass is conserved.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, members and metrics |
| `inputs` | ERF input deck |
| `reduce.py` | spectra and number and mass ratios of one run |
| `makeReference.py` | writes `reference.npz` from the analytic solution |
| `reference.npz` | reference spectra at 1200 s and 3600 s |
