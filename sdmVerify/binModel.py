"""! @file binModel.py
@brief Bin model of the stochastic collection equation: the flux method of Bott (1998).

The mass grid is logarithmic with a fixed mass ratio 2^(1/s) between bins. For every pair of bins,
the mass of the coalesced drops is added to the bin that holds it, and a part of it is advected on
to the next bin with the exponential flux of Bott (1998, J. Atmos. Sci. 55, 2284-2293). Unlike the
original code, which updates the bins pair by pair, all pairs of a step use the same state, two such
steps form one time step of Heun's method, and collisions of two drops of the same bin are included.
Where the drops leaving a bin in one step would exceed its content, its collisions are scaled down,
so that the mass density stays non-negative and the total mass is conserved.
"""

import numpy as np

## Number concentration below which a bin takes no part in collisions, m-3.
NUMBER_FLOOR = 1.0e-12

## Bound of ln(G_{k+1} / G_k) in the flux, against overflow of the exponentials.
LOG_RATIO_BOUND = 60.0


class BinModel:
  """! @brief Mass densities of the bins of a logarithmic mass grid, advanced by the flux method."""

  def __init__(self, kernel, radius_min, radius_max, bins_per_doubling, density=1000.0):
    """! @brief Grid and pair tables.
    @param kernel function K(m1, m2) of two arrays of drop masses in kg, m3 s-1
    @param radius_min radius of the smallest bin, m
    @param radius_max radius that the largest bin reaches, m
    @param bins_per_doubling number s of bins per doubling of the drop mass
    @param density drop density, kg m-3
    """
    mass_min, mass_max = (4.0 / 3.0 * np.pi * density * r**3 for r in (radius_min, radius_max))
    count = int(np.ceil(bins_per_doubling * np.log2(mass_max / mass_min))) + 1
    self.d_ln_mass = np.log(2.0) / bins_per_doubling
    self.mass = mass_min * np.exp(self.d_ln_mass * np.arange(count))
    self.radius = np.cbrt(self.mass / (4.0 / 3.0 * np.pi * density))
    self.content = np.zeros(count)
    self.small, self.large = np.triu_indices(count)
    merged = self.mass[self.small] + self.mass[self.large]
    position = np.log(merged / mass_min) / self.d_ln_mass
    self.target = np.minimum(np.floor(position + 1.0e-9).astype(int), count - 1)
    self.courant = np.where(self.target < count - 1, np.clip(position - self.target, 0.0, 1.0), 0.0)
    rate = kernel(self.mass[self.small], self.mass[self.large])
    self.rate = np.where(self.small == self.large, 0.5 * rate, rate)

  def setExponential(self, number_density, mean_mass):
    """! @brief Exponential distribution in drop mass, integrated over every bin.
    @param number_density drop number concentration, m-3
    @param mean_mass mean drop mass, kg
    """
    half = np.exp(0.5 * self.d_ln_mass)
    edges = np.append(self.mass / half, self.mass[-1] * half) / mean_mass
    below = -np.expm1(-edges) - edges * np.exp(-edges)
    self.content = number_density * mean_mass * np.diff(below)

  def step(self, dt):
    """! @brief Advance the bin contents (mass per volume of air, kg m-3) by one time step.

    Heun's second-order method: the mean of the state and of two successive collection steps.
    @param dt time step, s
    """
    self.content = 0.5 * (self.content + self.collect(self.collect(self.content, dt), dt))

  def collect(self, start, dt):
    """! @brief Bin contents after one forward step of the collisions.
    @param start bin contents at the start, kg m-3
    @param dt time step, s
    @return bin contents, kg m-3
    """
    count = self.mass.size
    number = start / self.mass
    occupied = number > NUMBER_FLOOR
    pairs = np.flatnonzero(occupied[self.small] & occupied[self.large])
    i, j, k = self.small[pairs], self.large[pairs], self.target[pairs]
    collisions = dt * self.rate[pairs] * number[i] * number[j]
    leaves = k != j
    removed = np.bincount(i, collisions, count) + np.bincount(j, collisions * leaves, count)
    limit = np.minimum(1.0, number / np.maximum(removed, np.finfo(float).tiny))
    collisions *= np.minimum(limit[i], np.where(leaves, limit[j], 1.0))

    lost = np.bincount(i, collisions, count) + np.bincount(j, collisions * leaves, count)
    merged = collisions * (self.mass[i] + self.mass[j])
    gained = np.bincount(k, np.where(leaves, merged, collisions * self.mass[i]), count)
    content = np.maximum(start - lost * self.mass, 0.0) + gained

    above = np.append(content[1:], 0.0)
    log_ratio = np.log((above + 1.0e-300) / (content + 1.0e-300))
    x1 = np.clip(log_ratio, -LOG_RATIO_BOUND, LOG_RATIO_BOUND)[k]
    c = self.courant[pairs]
    flat = np.abs(x1) < 1.0e-6
    safe = np.where(flat, 1.0, x1)
    fraction = np.where(flat, c, (np.exp(0.5 * safe) - np.exp(safe * (0.5 - c))) / safe)
    fraction = np.where(c > 0.0, np.clip(fraction, 0.0, 1.0), 0.0)
    flux = np.minimum(np.bincount(k, merged * fraction, count), content)
    content -= flux
    content[1:] += flux[:-1]
    return content

  def spectrum(self, radius_um, sigma=None):
    """! @brief Mass density per unit ln R, g m-3, on a radius grid.
    @param radius_um radius grid, um
    @param sigma width in ln R of the Gaussian kernel of ERF's spectrum diagnostic; None for the
           bin values interpolated in ln R
    @return array over radius_um
    """
    ln_out = np.log(np.asarray(radius_um) * 1.0e-6)
    ln_bin = np.log(self.radius)
    if sigma is None:
      g = self.content / (self.d_ln_mass / 3.0)
      return 1.0e3 * np.interp(ln_out, ln_bin, g, left=0.0, right=0.0)
    weights = np.exp(-0.5 * ((ln_out[:, None] - ln_bin[None, :]) / sigma) ** 2) / (np.sqrt(2.0 * np.pi) * sigma)
    return 1.0e3 * weights @ self.content


def solveCollection(
  kernel,
  number_density,
  mean_mass,
  times,
  radius_um,
  sigma=None,
  bins_per_doubling=16,
  dt=1.0,
  radius_min=0.6e-6,
  radius_max=8.0e-3,
  density=1000.0,
):
  """! @brief Spectra of the collection equation from an exponential distribution in drop mass.
  @param kernel function K(m1, m2) of two arrays of drop masses in kg, m3 s-1
  @param number_density initial drop number concentration, m-3
  @param mean_mass initial mean drop mass, kg
  @param times increasing times of the spectra, s, multiples of dt
  @param radius_um radius grid of the spectra, um
  @param sigma see BinModel.spectrum
  @param bins_per_doubling number of bins per doubling of the drop mass
  @param dt time step, s
  @param radius_min radius of the smallest bin, m
  @param radius_max radius that the largest bin reaches, m
  @param density drop density, kg m-3
  @return dictionary from time to array over radius_um, g m-3 per unit ln R
  """
  model = BinModel(kernel, radius_min, radius_max, bins_per_doubling, density)
  model.setExponential(number_density, mean_mass)
  spectra, done = {}, 0
  for time in times:
    steps = round(time / dt)
    if not np.isclose(steps * dt, time) or steps < done:
      raise ValueError(f"time {time} s: not an increasing multiple of dt = {dt} s")
    for _ in range(steps - done):
      model.step(dt)
    done = steps
    spectra[time] = model.spectrum(radius_um, sigma)
  return spectra
