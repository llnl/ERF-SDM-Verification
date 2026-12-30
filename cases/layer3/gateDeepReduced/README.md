# gateDeepReduced

Deep GATE convection on a reduced domain, super-droplets and Morrison, against the baseline ensemble.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the points of the sweep, members and metrics |
| `inputs` | ERF input deck of the super-droplet point |
| `input_sounding` | GATE sounding |
| `reduce.py` | water paths, cloud top, precipitation and mean profiles of one member |

The GATE heating and moistening rates of ERF (`ERF_UpdateRhoThetaSources_GATE.H`,
`ERF_UpdateRhoQtSources_GATE.H`) are rates per unit mass, so the deck sets
`erf.custom_forcing_uses_primitive_vars = true`, as ERF's own GATE decks do. The plotfiles of the
stretched grid hold uniform computational heights; `reduce.py` maps cloud tops to the physical
heights of the `mean` data log.
