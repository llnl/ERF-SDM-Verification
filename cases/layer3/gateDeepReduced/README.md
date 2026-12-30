# gateDeepReduced

Deep GATE convection on a reduced domain, super-droplets and Morrison, against the baseline ensemble.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the points of the sweep, members and metrics |
| `inputs` | ERF input deck of the super-droplet point |
| `input_sounding` | GATE sounding |
| `reduce.py` | water paths, cloud top, precipitation and mean profiles of one member |

The deck reduces the domain of the full deep GATE runs and keeps their
`erf.custom_forcing_uses_primitive_vars = false`. ERF then adds its GATE heating and moistening
rates (`ERF_UpdateRhoThetaSources_GATE.H`, `ERF_UpdateRhoQtSources_GATE.H`), which are rates per
unit mass, to the conserved variables directly, so the applied rates are the per-mass rates divided
by the density: about 0.9 times them at the surface, 2.4 times at 10 km and 4 times at 14 km.
The plotfiles of the stretched grid hold uniform computational heights; `reduce.py` maps cloud
tops to the physical heights of the `mean` data log.
