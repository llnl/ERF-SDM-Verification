# Condensation and evaporation: ventilation factor

Case `ventilationFactor` (`cases/layer2/ventilationFactor`).

This case verifies the ventilation factor of the condensation and evaporation rate. We measure it
from drops that evaporate with and without ventilation and compare it with its fit formula.

## Physics

- Without collisions or transport, a drop of radius $R$ evaporates as

$$
\frac{dR^2}{dt} = \frac{2 f_v (S - 1)}{F}
$$

- $S$ is the saturation ratio, $F$ the sum of the heat and vapour resistances, and $f_v$ the
  ventilation factor ($f_v = 1$ without ventilation).
- The change of $R^2$ with ventilation divided by the change without it measures $f_v$.
- Reference: the fit formula of ERF with its default coefficients, which the ERF documentation
  attributes to Bayley et al. (2025), Eq. 3:

$$
f_v = \min\left(1 + \frac{x_1 x_2}{x_1 + x_2},\; 20\right), \qquad x_k = \alpha_k R^{\beta_k}
$$

- $\alpha_1 = 6.954 \times 10^7$, $\beta_1 = 1.963$, $\alpha_2 = 1.069 \times 10^3$,
  $\beta_2 = 0.702$, with $R$ in m.

## Set-up

| Quantity | Value |
|---|---|
| domain | 0.8 m cube |
| grid | 8 x 8 x 8 cells, periodic |
| time step | 2e-4 s |
| duration | 20 steps (4 ms) |
| super-droplets | 1 per cell (512), at cell centres |
| number density | 100 m-3 (too few drops to change the air) |
| aerosol | NaCl, 1e-19 kg |
| switches | phase change only: no advection, gravity or collisions |
| air | `Bubble` problem without a bubble, moist background, `init_type = Uniform` |

| Radius | Fit $f_v$ |
|---|---|
| 20 um | 1.039 |
| 100 um | 1.616 |
| 500 um | 5.208 |
| 1 mm | 8.660 |
| 2 mm | 14.11 |
| 3 mm | 18.70 |
| 5 mm | 20 (limit) |

- Each radius runs twice, with `mass_change_ventilation` true and false. This gives 14 sweep points.

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `fv_vs_formula` | series | reference 1 | 1e-3 | measured $f_v$ / fit formula, against radius |

- The measured factor is the ratio of the changes of the mean $R^2$ between the first and the last
  plotfile.
- The ratio removes $S$ and $F$ to leading order, so no model of the air enters the reference.

## Figures

```{include} figures/ventilationFactor.md
```

## Members and cost

- Deterministic. One baseline and one test member.
- A member runs the 14 points in one job of one node with one rank, on Dane, Matrix and Tuolumne
  (limit 15 min).
- Work per point: 512 super-droplets over 20 steps. These are tiny runs, and the start-up of ERF sets
  the cost. The estimate rests on the size of the deck, not on a measurement.

## Notes

- The fit reaches its upper limit of 20 at a radius of 5 mm.

## References

- Bayley et al. (2025), Eq. 3, as named in the ERF documentation
  (`Docs/sphinx_doc/SuperDroplets.rst`). The documentation gives no full citation.
