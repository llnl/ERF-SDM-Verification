# Coalescence: Golovin kernel

Case `coalescenceGolovin` (`cases/layer2/coalescenceGolovin`).

Coalescence with the Golovin kernel in well-mixed boxes. It verifies the Monte Carlo coalescence
algorithm against an analytic solution of the collection equation.

## Physics

- Coalescence follows the Smoluchowski collection equation for the number density $n(x, t)$ of
  droplets of volume $x$,

  $$
  \frac{\partial n(x,t)}{\partial t} = \frac{1}{2}\int_0^x K(x-y, y)\, n(x-y,t)\, n(y,t)\, dy
  - n(x,t) \int_0^\infty K(x,y)\, n(y,t)\, dy .
  $$

- Golovin kernel, on droplet volumes: $K(x,y) = b\,(x+y)$ with $b$ = 1500 s$^{-1}$.
- Reference: the analytic solution of Golovin (1963) for $n(x,0) = (N_0/x_0)\, e^{-x/x_0}$,

  $$
  n(x,t) = \frac{N_0 (1-\tau)}{x \sqrt{\tau}}\, e^{-(1+\tau) x / x_0}\,
  I_1\!\left(\frac{2 x \sqrt{\tau}}{x_0}\right), \qquad \tau = 1 - e^{-b N_0 x_0 t},
  $$

  with the modified Bessel function $I_1$. The droplet number decays as
  $N(t)/N_0 = e^{-b N_0 x_0 t}$, with $b N_0 x_0$ = 0.0015 s$^{-1}$, and the mass is conserved.
- ERF samples super-droplet pairs with the linear sampling of Shima et al. (2009).
- ERF writes the droplet mass-density spectrum with a Gaussian kernel in $\ln R$,

  $$
  g(\ln R) = \sum_i \frac{\xi_i m_i}{V}
  \frac{1}{\sqrt{2\pi}\,\sigma} \exp\left[-\frac{(\ln R - \ln R_i)^2}{2\sigma^2}\right],
  \qquad \sigma = 0.62\, N_{\mathrm{SD}}^{-1/5},
  $$

  with multiplicity $\xi_i$, droplet mass $m_i$, box volume $V$ and $N_{\mathrm{SD}}$
  super-droplets in the domain. The reducer divides by the number of boxes, which gives the
  mean over the boxes.

## Set-up

| Quantity | Value |
|---|---|
| domain | 400 m x 400 m x 200 m, periodic |
| grid | 16 x 16 x 8 cells of 25 m |
| coalescence boxes | 32 independent boxes of 4^3 cells ($10^6$ m$^3$) |
| super-droplets | 128 per cell, 8192 per box, constant multiplicity |
| initial distribution | exponential in droplet mass, mean mass 1.19209728e-10 kg ($R_0$ = 30.531 um) |
| droplet number | 8388608 m$^{-3}$ ($2^{23}$) |
| liquid water content | 1 g m$^{-3}$ |
| solute | NaCl, 1e-22 kg per particle |
| time step | 0.05 s |
| duration | 3600 s |
| switches | coalescence only: no phase change, no motion of the super-droplets, no Brownian collisions |

The set-up is that of Fig. 2a of Shima et al. (2009).

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `g_1200` | spectrum | ensemble | - | $g(\ln R)$ at 1200 s (g m$^{-3}$) |
| `g_2400` | spectrum | ensemble | - | $g(\ln R)$ at 2400 s (g m$^{-3}$) |
| `g_3600` | spectrum | ensemble | - | $g(\ln R)$ at 3600 s (g m$^{-3}$) |
| `g_1200_vs_analytic` | spectrum | reference | 0.1 | $g(\ln R)$ at 1200 s (g m$^{-3}$) |
| `g_3600_vs_analytic` | spectrum | reference | 0.1 | $g(\ln R)$ at 3600 s (g m$^{-3}$) |
| `number_ratio_1200` | scalar | reference | 0.05 | $N$(1200 s) / $N$(0) |
| `number_ratio_3600` | scalar | reference | 0.05 | $N$(3600 s) / $N$(0) |
| `mass_ratio_3600` | scalar | invariant | 1e-9 | droplet mass (3600 s) / (0) |

- Reference and invariant tests divide the largest deviation by the largest magnitude of the
  reference ([acceptance](../acceptance.md)).
- The reference spectra (`reference.npz`, written by `makeReference.py`) are the analytic solution
  convolved with the Gaussian kernel of ERF's diagnostic, with $N_{\mathrm{SD}}$ = 262144.
- The reference number ratios are 0.165299 at 1200 s and 0.004517 at 3600 s.
- The mass ratio is a conserved quantity, with a tolerance at round-off level.

## Figures

```{include} figures/coalescenceGolovin.md
```

## Members and cost

- Stochastic: 50 baseline members, 5 test members, 10 rerun members, 2 members per job (a member takes about 14 min on Matrix: 72000 steps of 0.05 s).
- One node per job: 32 ranks on Dane, 4 ranks on Matrix and Tuolumne; walltime limit 1 h.
- Dane runs with `amr.max_grid_size=4` (32 grids); the deck uses 8 (4 grids).
- Each member advances 262144 super-droplets over 72000 steps. No measured timings are recorded
  in the case; the job limit allows 12 min per member.

## Notes

- The NaCl solute mass is negligible against the droplet mass.
- Spectra are on 160 radii, spaced geometrically from 1 to 5000 um.

## References

- Golovin, A. M. (1963). The solution of the coagulation equation for cloud droplets in a rising
  air current. Izvestiya Akademii Nauk SSSR, Seriya Geofizicheskaya 5, 783-791.
- Shima, S. et al. (2009). The super-droplet method for the numerical simulation of clouds and
  precipitation. Q. J. R. Meteorol. Soc. 135, 1307-1320. <https://doi.org/10.1002/qj.441>
