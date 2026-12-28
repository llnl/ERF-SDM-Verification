"""! @file makeSoundings.py
@brief Isothermal soundings of the sublimation shaft, one per relative humidity over ice.

The column is held at one temperature with a constant relative humidity over ice (the saturation
pressure of ERF), and the pressure is hydrostatic in the virtual temperature. Each sounding is
written to sounding_RH{rh} in this directory (rh in percent, for example sounding_RH82). Run from
the repository root: PYTHONPATH=. python3 cases/layer2/sublimationShaft/makeSoundings.py
"""

import math
from pathlib import Path

from reduce import R_D, SOUNDING_EPS, T_COLUMN, G, saturationPressureIce

## Relative humidities over ice of the sweep, percent.
HUMIDITIES = (75, 82, 90)

## Heat capacity of dry air of the potential temperature, J kg-1 K-1.
CP = 1004.0

## Reference pressure of the potential temperature and surface pressure, hPa.
P0, P_SURFACE = 1000.0, 1000.0

## Column top and spacing, m.
Z_TOP, DZ = 1000.0, 10.0


def mixingRatio(rh, pressure):
  """! @brief Water vapour mixing ratio of the column.
  @param rh relative humidity over ice, a fraction
  @param pressure hPa
  @return kg kg-1
  """
  e_s = saturationPressureIce(T_COLUMN) / 100.0
  return rh * (SOUNDING_EPS * e_s / (pressure - e_s))


def pressureAbove(pressure, qv_lo, qv_hi):
  """! @brief Pressure one level higher, hydrostatic in the mean virtual temperature of the layer.
  @param pressure pressure of the lower level, hPa
  @param qv_lo mixing ratio of the lower level
  @param qv_hi mixing ratio of the upper level
  @return hPa
  """
  t_v = 0.5 * (T_COLUMN * (1.0 + 0.61 * qv_lo) + T_COLUMN * (1.0 + 0.61 * qv_hi))
  return pressure * math.exp(-G * DZ / (R_D * t_v))


def sounding(rh_percent):
  """! @brief Lines of the ERF input sounding of one humidity.
  @param rh_percent relative humidity over ice, percent
  @return text of the sounding file
  """
  rh = rh_percent / 100.0
  pressures = [P_SURFACE]
  qv = [mixingRatio(rh, P_SURFACE)]
  for _ in range(round(Z_TOP / DZ)):
    estimate = pressureAbove(pressures[-1], qv[-1], qv[-1])
    pressures.append(pressureAbove(pressures[-1], qv[-1], mixingRatio(rh, estimate)))
    qv.append(mixingRatio(rh, pressures[-1]))
  theta = [T_COLUMN * (P0 / p) ** (R_D / CP) for p in pressures]
  lines = [f"{pressures[0]:10.4f} {theta[0]:12.6f} {qv[0] * 1e3:12.6f}"]
  lines += [
    f"{k * DZ:12.4f} {th:12.6f} {q * 1e3:12.6f} {0.0:10.5f} {0.0:10.5f}"
    for k, (th, q) in enumerate(zip(theta, qv, strict=True))
  ]
  return "\n".join(lines) + "\n"


def main():
  """! @brief Write the soundings next to this script."""
  here = Path(__file__).resolve().parent
  for rh in HUMIDITIES:
    (here / f"sounding_RH{rh}").write_text(sounding(rh))


if __name__ == "__main__":
  main()
