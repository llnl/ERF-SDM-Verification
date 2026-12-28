"""! @file makeSoundings.py
@brief Sounding of the ice shaft in three zones of humidity (Brdar and Seifert 2018, Sec. 2.4.2).

The temperature falls linearly with height from 0 C at the surface. The air is 2 % supersaturated over
ice above 2 km, saturated over water between 1 and 2 km, and below 1 km its relative humidity over
water falls downward from 100 % by 0.05 % per m. The saturation pressures are those of Bolton (1980)
over water and Buck (1981) over ice, and the pressure is hydrostatic. The sounding is written to
input_sounding in this directory. Run from anywhere: python3 cases/layer2/iceShaft/makeSoundings.py
"""

import math
from pathlib import Path

## Gas constant and heat capacity of dry air, J kg-1 K-1, and gravity, m s-2.
R_D, CP, G = 287.0, 1004.0, 9.81

## Reference pressure of the potential temperature and surface pressure, hPa.
P0, P_SURFACE = 1000.0, 1000.0

## Ratio of the gas constants of the mixing ratio.
EPS = 0.622

## Surface temperature, K, and lapse rate, K m-1.
T_SURFACE, LAPSE = 273.15, 0.0062

## Column top, lower and upper boundary of the water-saturated layer, and spacing, m.
Z_TOP, H1, H2, DZ = 5000.0, 1000.0, 2000.0, 20.0

## Decrease of the relative humidity below H1, per m, and ice supersaturation above H2.
RH_LAPSE, SI_TOP = 0.0005, 0.02


def vapourPressure(z, temperature):
  """! @brief Vapour pressure of the three-zone profile.
  @param z height, m
  @param temperature K
  @return hPa
  """
  t_c = temperature - 273.15
  if z >= H2:
    return (1.0 + SI_TOP) * 6.1115 * math.exp(22.452 * t_c / (272.55 + t_c))
  e_water = 6.112 * math.exp(17.67 * t_c / (t_c + 243.5))
  if z >= H1:
    return e_water
  return max(1.0 - RH_LAPSE * (H1 - z), 0.0) * e_water


def sounding():
  """! @brief Lines of the ERF input sounding.
  @return text of the sounding file
  """
  heights = [k * DZ for k in range(round(Z_TOP / DZ) + 1)]
  temperatures = [T_SURFACE - LAPSE * z for z in heights]
  pressures = [P_SURFACE]
  e_0 = vapourPressure(heights[0], temperatures[0])
  qv = [EPS * e_0 / (P_SURFACE - e_0)]
  for k in range(1, len(heights)):
    tv_below = temperatures[k - 1] * (1.0 + 0.61 * qv[k - 1])
    pressure = pressures[k - 1] * math.exp(-G * DZ / (R_D * tv_below))
    e = vapourPressure(heights[k], temperatures[k])
    q = EPS * e / (pressure - e)
    tv_mean = 0.5 * (temperatures[k - 1] * (1 + 0.61 * qv[k - 1]) + temperatures[k] * (1 + 0.61 * q))
    pressures.append(pressures[k - 1] * math.exp(-G * DZ / (R_D * tv_mean)))
    e = vapourPressure(heights[k], temperatures[k])
    qv.append(EPS * e / (pressures[k] - e))
  theta = [t * (P0 / p) ** (R_D / CP) for t, p in zip(temperatures, pressures, strict=True)]
  lines = [f"{pressures[0]:10.4f} {theta[0]:12.6f} {qv[0] * 1e3:12.6f}"]
  lines += [
    f"{z:12.4f} {th:12.6f} {q * 1e3:12.6f} {0.0:10.5f} {0.0:10.5f}" for z, th, q in zip(heights, theta, qv, strict=True)
  ]
  return "\n".join(lines) + "\n"


def main():
  """! @brief Write the sounding next to this script."""
  (Path(__file__).resolve().parent / "input_sounding").write_text(sounding())


if __name__ == "__main__":
  main()
