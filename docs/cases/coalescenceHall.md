# Coalescence: Hall kernel

Case `coalescenceHall` (`cases/layer2/coalescenceHall`).

Coalescence with the Hall kernel in well-mixed boxes. It verifies gravitational coalescence,
with the droplet fall speeds, against the baseline ensemble.

## Physics

- Coalescence follows the Smoluchowski collection equation for the number density $n(x, t)$ of
  droplets of volume $x$,

  $$
  \frac{\partial n(x,t)}{\partial t} = \frac{1}{2}\int_0^x K(x-y, y)\, n(x-y,t)\, n(y,t)\, dy
  - n(x,t) \int_0^\infty K(x,y)\, n(y,t)\, dy .
  $$

- Hall kernel: the gravitational kernel

  $$
  K(R, r) = E(R, r)\, \pi (R + r)^2\, |v(R) - v(r)|, \qquad R \ge r,
  $$

  with droplet radii $R$ and $r$, fall speeds $v$ and collision efficiency $E$. ERF interpolates
  $E$ bilinearly in a table over collector radii from 6 to 300 um and radius ratios from 0 to 1,
  after Hall (1980), and holds the edge values outside the range of radii.
- Reference: the baseline ensemble. The kernel has no analytic solution. The spectra figure also
  compares with a bin-model solution of the collection equation, the flux method of Bott (1998),
  computed with ERF's kernel and droplet fall speed (`sdmVerify/coalescenceReference.py`) and
  convolved with the Gaussian kernel of the spectrum below, so that it is what ERF's diagnostic
  would show for the exact solution. The figure starts from the initial spectrum at 0 s. No metric
  is tested against the bin model.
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
| duration | 1800 s |
| air | 1013.25 hPa and 293.15 K (`prob.rho_0`, `prob.T_0`, `prob.T_pert = 0`) |
| switches | coalescence only: no phase change, no motion of the super-droplets, no Brownian collisions |

- The kernel is `coalescence_kernel = "Halls"`, with `kernel_relative_velocity = "absolute_velocity"`.
- `include_advection = true` gives each droplet its fall speed (ERF's default droplet fall-speed
  model, `CloudRainShima`). `advect_with_flow` and `advect_with_gravity` are false, so positions
  stay fixed and the boxes stay well mixed.
- The "Bubble" problem of the uniform initial state cools the air by 15 K unless `prob.T_pert = 0`,
  and the uniform state has a density of 1 kg m$^{-3}$ unless `prob.rho_0` is set. The air state
  sets the fall speeds and so the kernel.
- The set-up is that of Fig. 2b of Shima et al. (2009). The bin-model reference agrees with its
  flux-method solution (peak of 1.15 g m$^{-3}$ near 1.7 mm at 1800 s).

## Metrics

| Metric | Kind | Test | Tolerance | Quantity |
|---|---|---|---|---|
| `g_600` | spectrum | ensemble | - | $g(\ln R)$ at 600 s (g m$^{-3}$) |
| `g_1200` | spectrum | ensemble | - | $g(\ln R)$ at 1200 s (g m$^{-3}$) |
| `g_1800` | spectrum | ensemble | - | $g(\ln R)$ at 1800 s (g m$^{-3}$) |
| `number_ratio_1800` | scalar | ensemble | - | $N$(1800 s) / $N$(0) |
| `mass_ratio_1800` | scalar | invariant | 1e-9 | droplet mass (1800 s) / (0) |

- Ensemble tests compare the test members with the baseline members
  ([acceptance](../acceptance.md)).
- The mass ratio is a conserved quantity, with a tolerance at round-off level.

## Figures

```{include} figures/coalescenceHall.md
```

## Members and cost

- Stochastic: 50 baseline members, 5 test members, 10 rerun members, 5 members per job.
- One node per job: 32 ranks on Dane, 4 ranks on Matrix and Tuolumne; walltime limit 1 h.
- Dane runs with `amr.max_grid_size=4` (32 grids); the deck uses 8 (4 grids).
- Each member advances 262144 super-droplets over 36000 steps. No measured timings are recorded
  in the case; the job limit allows 12 min per member.

## Notes

- The NaCl solute mass is negligible against the droplet mass.
- Spectra are on 160 radii, spaced geometrically from 1 to 5000 um.

## References

- Bott, A. (1998). A flux method for the numerical solution of the stochastic collection
  equation. J. Atmos. Sci. 55, 2284-2293.
  <https://doi.org/10.1175/1520-0469(1998)055%3C2284:AFMFTN%3E2.0.CO;2>
- Hall, W. D. (1980). A detailed microphysical model within a two-dimensional dynamic framework:
  model description and preliminary results. J. Atmos. Sci. 37, 2486-2507.
  <https://doi.org/10.1175/1520-0469(1980)037%3C2486:ADMMWA%3E2.0.CO;2>
- Shima, S. et al. (2009). The super-droplet method for the numerical simulation of clouds and
  precipitation. Q. J. R. Meteorol. Soc. 135, 1307-1320. <https://doi.org/10.1002/qj.441>
