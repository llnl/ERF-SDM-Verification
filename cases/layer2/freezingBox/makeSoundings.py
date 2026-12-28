"""! @file makeSoundings.py
@brief Isothermal, water-saturated soundings of the freezing box, one per scan temperature.

The box is held at one temperature, with a relative humidity of 100 % over water (Bolton 1980
saturation pressure), so that the droplets neither grow nor evaporate before they freeze. Each
sounding is written to sounding_T{t} in this directory (t in degrees Celsius, for example
sounding_T-24). Run from the repository root: PYTHONPATH=. python3 cases/layer2/freezingBox/makeSoundings.py
"""

import math
from pathlib import Path

## Scan temperatures, degrees Celsius.
TEMPERATURES_C = (-14, -16, -18, -20, -22, -24, -26, -28, -30, -32)

## Gas constant of dry air, heat capacity, gravity, reference pressure (hPa), Rd/Rv, 0 C in K.
RD, CP, G, P0, EPS, T0 = 287.0, 1004.0, 9.81, 1000.0, 0.622, 273.15

## Column top and spacing (m), surface pressure (hPa).
Z_TOP, DZ, P_SURFACE = 40.0, 10.0, 1000.0


def saturationPressure(temperature):
  """! @brief Saturation vapour pressure over water (Bolton 1980), hPa.
  @param temperature K
  @return hPa
  """
  t_c = temperature - T0
  return 6.112 * math.exp(17.67 * t_c / (t_c + 243.5))


def sounding(t_c):
  """! @brief Lines of the ERF input sounding of an isothermal, saturated column.
  @param t_c temperature, degrees Celsius
  @return text of the sounding file
  """
  temperature = t_c + T0
  levels = round(Z_TOP / DZ)
  heights = [k * DZ for k in range(levels + 1)]
  pressures = [P_SURFACE]
  for _ in range(levels):
    pressures.append(pressures[-1] * math.exp(-G * DZ / (RD * temperature)))
  e_s = saturationPressure(temperature)
  qv = [EPS * e_s / (p - e_s) for p in pressures]
  theta = [temperature * (P0 / p) ** (RD / CP) for p in pressures]
  lines = [f"{pressures[0]:10.4f} {theta[0]:12.6f} {qv[0] * 1e3:12.6f}"]
  lines += [
    f"{z:12.4f} {th:12.6f} {q * 1e3:12.6f} {0.0:10.5f} {0.0:10.5f}" for z, th, q in zip(heights, theta, qv, strict=True)
  ]
  return "\n".join(lines) + "\n"


def main():
  """! @brief Write the soundings next to this script."""
  here = Path(__file__).resolve().parent
  for t_c in TEMPERATURES_C:
    (here / f"sounding_T{t_c}").write_text(sounding(t_c))


if __name__ == "__main__":
  main()
