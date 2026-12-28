# meltingBox

Gradual melting of pure-ice super-droplets (`1e-14 kg`, a 1.4 um sphere) in a warm (about
+29 C), dry, uniform box with no transport, coalescence or gravity. During melting the only
process acting is the melt rate of Seifert and Beheng (2006, Eq. 72),
https://doi.org/10.1007/s00703-005-0112-4. The ice mass and the melt time are compared with this
equation integrated with the box state of the run, and the ice and liquid mass together are
conserved until the ice is gone.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, members and metrics |
| `inputs` | ERF input deck |
| `reduce.py` | ice mass and melt time against the melt-rate equation |
