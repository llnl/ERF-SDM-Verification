"""! @file makeSoundings.py
@brief Isothermal, water-saturated sounding of the riming shaft.

The column is held at -10 C with 100 % relative humidity over water (Bolton's saturation pressure),
and the pressure is hydrostatic at that temperature. The sounding is written to input_sounding in
this directory; all points of the sweep use it. Run from the repository root:
PYTHONPATH=. python3 cases/layer2/rimingShaft/makeSoundings.py
"""

import math
from pathlib import Path

from reduce import P_SURFACE, R_D, SOUNDING_EPS, T_COLUMN, G, saturationPressureWater

## Heat capacity of dry air of the potential temperature, J kg-1 K-1.
CP = 1004.0

## Reference pressure of the potential temperature, hPa.
P0 = 1000.0

## Column top and spacing, m.
Z_TOP, DZ = 1000.0, 10.0


def sounding():
  """! @brief Lines of the ERF input sounding.
  @return text of the sounding file
  """
  e_s = saturationPressureWater(T_COLUMN)
  pressures = [P_SURFACE / 100.0]
  for _ in range(round(Z_TOP / DZ)):
    pressures.append(pressures[-1] * math.exp(-G * DZ / (R_D * T_COLUMN)))
  qv = [SOUNDING_EPS * e_s / (p - e_s) for p in pressures]
  theta = [T_COLUMN * (P0 / p) ** (R_D / CP) for p in pressures]
  lines = [f"{pressures[0]:10.4f} {theta[0]:12.6f} {qv[0] * 1e3:12.6f}"]
  lines += [
    f"{k * DZ:12.4f} {th:12.6f} {q * 1e3:12.6f} {0.0:10.5f} {0.0:10.5f}"
    for k, (th, q) in enumerate(zip(theta, qv, strict=True))
  ]
  return "\n".join(lines) + "\n"


def main():
  """! @brief Write the sounding next to this script."""
  (Path(__file__).resolve().parent / "input_sounding").write_text(sounding())


if __name__ == "__main__":
  main()
