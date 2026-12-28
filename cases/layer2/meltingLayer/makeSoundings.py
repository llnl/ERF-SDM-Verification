"""! @file makeSoundings.py
@brief Soundings of the melting layer, one per relative humidity and lapse rate.

The temperature is 0 C at the top of the column and increases downward at a constant lapse rate,
with a constant relative humidity over water (Bolton 1980) and a hydrostatic pressure. Each
sounding is written to sounding_RH{rh}_L{lapse} in this directory (rh in percent, lapse in tenths
of K per 100 m, for example sounding_RH95_L06). Run from the repository root:
PYTHONPATH=. python3 cases/layer2/meltingLayer/makeSoundings.py
"""

import math
from pathlib import Path

from reduce import R_D, T_MELT, G

## Relative humidity over water (percent) and lapse rate (K per 100 m) of each sounding.
SOUNDINGS = ((100, 1.0), (100, 0.6), (95, 0.6), (90, 0.6))

## Heat capacity of dry air of the potential temperature, J kg-1 K-1.
CP = 1004.0

## Reference pressure of the potential temperature and surface pressure, hPa.
P0, P_SURFACE = 1000.0, 1000.0

## Ratio of the gas constants that the soundings use for the mixing ratio.
SOUNDING_EPS = 0.622

## Column top (the 0 C level) and spacing, m.
Z_TOP, DZ = 800.0, 10.0


def saturationMixingRatio(temperature, pressure):
  """! @brief Saturation mixing ratio over water with the pressure of Bolton (1980).
  @param temperature K
  @param pressure hPa
  @return kg kg-1
  """
  t_c = temperature - T_MELT
  e_s = 6.112 * math.exp(17.67 * t_c / (t_c + 243.5))
  return SOUNDING_EPS * e_s / (pressure - e_s)


def sounding(rh_percent, lapse):
  """! @brief Lines of the ERF input sounding of one humidity and lapse rate.
  @param rh_percent relative humidity over water, percent
  @param lapse lapse rate, K per 100 m
  @return text of the sounding file
  """
  gamma = lapse / 100.0
  rh = rh_percent / 100.0
  levels = round(Z_TOP / DZ)
  z = [k * DZ for k in range(levels + 1)]
  temperature = [T_MELT + gamma * (Z_TOP - zk) for zk in z]
  pressure = [P_SURFACE]
  qv = [rh * saturationMixingRatio(temperature[0], P_SURFACE)]
  for k in range(1, levels + 1):
    t_v_lo = temperature[k - 1] * (1.0 + 0.61 * qv[k - 1])
    estimate = pressure[k - 1] * math.exp(-G * DZ / (R_D * t_v_lo))
    q_estimate = rh * saturationMixingRatio(temperature[k], estimate)
    t_v = 0.5 * (t_v_lo + temperature[k] * (1.0 + 0.61 * q_estimate))
    pressure.append(pressure[k - 1] * math.exp(-G * DZ / (R_D * t_v)))
    qv.append(rh * saturationMixingRatio(temperature[k], pressure[k]))
  theta = [t * (P0 / p) ** (R_D / CP) for t, p in zip(temperature, pressure, strict=True)]
  lines = [f"{pressure[0]:10.4f} {theta[0]:12.6f} {qv[0] * 1e3:12.6f}"]
  lines += [
    f"{zk:12.4f} {th:12.6f} {q * 1e3:12.6f} {0.0:10.5f} {0.0:10.5f}" for zk, th, q in zip(z, theta, qv, strict=True)
  ]
  return "\n".join(lines) + "\n"


def main():
  """! @brief Write the soundings next to this script."""
  here = Path(__file__).resolve().parent
  for rh, lapse in SOUNDINGS:
    (here / f"sounding_RH{rh}_L{round(10 * lapse):02d}").write_text(sounding(rh, lapse))


if __name__ == "__main__":
  main()
