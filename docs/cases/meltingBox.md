# Melting: box

Case `meltingBox` (`cases/layer2/meltingBox`).

This case verifies the gradual melting of ice super-droplets. We compare the ice mass and the melt
time of a warm box with the melt-rate equation that ERF implements.

## Physics

- Melting is the only active process. There is no transport, coalescence or gravity.
- The melt rate of an ice particle follows Seifert and Beheng (2006), Eq. 72:

$$
\frac{dm_i}{dt} = -\frac{4\pi C}{L_f}\, f \left[ K_a (T - T_0)
  + \frac{L_v D_v}{R_v} \left( \frac{e_\infty}{T} - \frac{e_{sw}(T_0)}{T_0} \right) \right]
$$

- $C$ is the capacitance of the ice sphere (its radius), $f$ the ventilation factor, $T_0 = 273.15$ K,
  $L_f$ and $L_v$ the latent heats of fusion and vaporization, $K_a$ the thermal conductivity of air,
  $D_v$ the diffusivity of vapour, and $e_\infty$ the ambient vapour pressure.
- $f = 1 + 0.14 X^2$ for $X \le 1$ and $f = 0.86 + 0.28 X$ otherwise, with
  $X = \mathrm{Sc}^{1/3} \mathrm{Re}^{1/2}$.
- Reference: this equation, integrated (RK4) for one particle with the box state of the run.

## Set-up

| Quantity | Value |
|---|---|
| domain | 0.04 m cube |
| grid | 4 x 4 x 4 cells, periodic in x and y, slip walls in z |
| time step | 1e-5 s |
| duration | 200 steps (2 ms) |
| super-droplets | 1 per cell (64), at cell centres |
| number density | 1e7 m-3 |
| initial ice mass | 1e-14 kg (a 1.4 um sphere) |
| initial liquid water | none |
| aerosol | NaCl, 1e-19 kg |
| air | uniform, about +29 C and dry (temperature perturbation of +20 K) |

- Gravity, coalescence and both advection switches of the super-droplets are off.
- Plotfiles are written every 20 steps. The ice is gone near step 65.

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `ice_mass_vs_theory` | series | reference 1 | 0.02 | ice mass / mass of the melt-rate equation |
| `melt_time_vs_theory` | scalar | reference 1 | 0.05 | melt time / melt time of the equation |
| `total_mass_ratio` | series | invariant 1 | 1e-6 | (ice + liquid) mass / initial ice mass |
| `box_temperature_c` | scalar | baseline | 1e-6 | box temperature (C) |

- The reference uses the temperature, humidity and density of the first plotfile written during
  melting, and the median terminal velocity of the run. It uses the constants of ERF.
- The ice mass is compared while the reference holds at least 0.3 of the initial mass. ERF
  integrates the melt rate with forward Euler. Its error is about 1 % at 0.3 of the initial mass and
  about 4 % at 0.1 for this time step.
- The ice and liquid mass together are conserved until the ice is gone.
- The box temperature guards the set-up: a change of it changes the reference.

## Figures

```{include} figures/meltingBox.md
```

## Members and cost

- Deterministic. One baseline and one test member.
- One member is one job of one node with one rank, on Dane, Matrix and Tuolumne (limit 10 min).
- Work per member: 64 super-droplets over 200 steps. This is a tiny run, and the start-up of ERF
  sets its cost. The figure rests on the size of the deck, not on a measurement.

## Notes

- The temperature perturbation puts the surface of the dry ice above 0 C, so that the ice melts.

## References

- Seifert, A. and K. D. Beheng (2006): A two-moment cloud microphysics parameterization for
  mixed-phase clouds. Part 1: Model description. Meteorol. Atmos. Phys., 92, 45-66,
  [doi:10.1007/s00703-005-0112-4](https://doi.org/10.1007/s00703-005-0112-4).
