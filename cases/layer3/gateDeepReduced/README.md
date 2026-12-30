# gateDeepReduced

Deep GATE convection on a reduced domain, super-droplets and Morrison, against the baseline ensemble.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the points of the sweep, members and metrics |
| `inputs` | ERF input deck of the super-droplet point |
| `input_sounding` | GATE sounding |
| `reduce.py` | water paths, cloud top, precipitation and mean profiles of one member |

The deck sets `erf.custom_forcing_uses_primitive_vars = false`: ERF adds the GATE heating and
moistening rates (`ERF_UpdateRhoThetaSources_GATE.H`, `ERF_UpdateRhoQtSources_GATE.H`) to the
tendencies of rho theta and rho q_t without the factor rho, so the forcing of theta and q_t is the
rate divided by the density (2.4 times the rate at 10 km, 0.87 times at the surface). With the
value `true` the forcing is the rate itself, and in 24 h the clouds of this domain stay below 6.7 km
and form no ice.

The plotfiles of the stretched grid hold uniform computational heights; `reduce.py` maps cloud tops
to the physical heights of the `mean` data log.
