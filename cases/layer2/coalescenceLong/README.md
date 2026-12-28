# coalescenceLong

Long-kernel coalescence (geometric sweep-out with the collection efficiencies of Long (1974) and the
terminal velocities of the drops) in 32 independent well-mixed boxes of `10^6 m^3`, each with
8192 super-droplets of constant multiplicity, from an exponential distribution
(`R0 = 30.531 um`, `N0 = 2^23 m-3`, 1 g m-3), to 1800 s. The setup is Fig. 4 of Shima et al.
(2009), https://doi.org/10.1002/qj.441. The kernel has no analytic solution: the spectra and the
number ratio are compared with the baseline ensemble, and the droplet mass is conserved.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, members and metrics |
| `inputs` | ERF input deck |
| `reduce.py` | spectra and number and mass ratios of one run |
