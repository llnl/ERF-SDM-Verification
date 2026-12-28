"""! @file makeSoundings.py
@brief Water-saturated sounding of the freezing shaft, cooling linearly with height.

The temperature falls from -8 C at the ground by 8 K per km, the relative humidity over water is
100 % (Bolton 1980 saturation pressure), so that the droplets neither evaporate nor grow much
before they freeze, and the pressure is hydrostatic in the virtual temperature. The sounding is
written to input_sounding in this directory. Run from the repository root:
python3 cases/layer2/freezingShaft/makeSoundings.py
"""

import math
from pathlib import Path

## Temperature at the ground, degrees Celsius, and lapse rate, K m-1.
T_BOTTOM_C, LAPSE = -8.0, 8.0e-3

## Gas constant of dry air, heat capacity, gravity, reference pressure (hPa), Rd/Rv, 0 C in K.
RD, CP, G, P0, EPS, T0 = 287.0, 1004.0, 9.81, 1000.0, 0.622, 273.15

## Column top and spacing (m), surface pressure (hPa).
Z_TOP, DZ, P_SURFACE = 4000.0, 20.0, 1000.0


def saturationPressure(temperature):
  """! @brief Saturation vapour pressure over water (Bolton 1980), hPa.
  @param temperature K
  @return hPa
  """
  t_c = temperature - T0
  return 6.112 * math.exp(17.67 * t_c / (t_c + 243.5))


def mixingRatio(temperature, pressure):
  """! @brief Saturation mixing ratio over water.
  @param temperature K
  @param pressure hPa
  @return kg kg-1
  """
  e_s = saturationPressure(temperature)
  return EPS * e_s / (pressure - e_s)


def sounding():
  """! @brief Lines of the ERF input sounding.
  @return text of the sounding file
  """
  levels = round(Z_TOP / DZ)
  heights = [k * DZ for k in range(levels + 1)]
  temperature = [T0 + T_BOTTOM_C - LAPSE * z for z in heights]
  pressures = [P_SURFACE]
  qv = [mixingRatio(temperature[0], P_SURFACE)]
  for k in range(1, levels + 1):
    t_v_lo = temperature[k - 1] * (1.0 + 0.61 * qv[k - 1])
    estimate = pressures[k - 1] * math.exp(-G * DZ / (RD * t_v_lo))
    t_v = 0.5 * (t_v_lo + temperature[k] * (1.0 + 0.61 * mixingRatio(temperature[k], estimate)))
    pressures.append(pressures[k - 1] * math.exp(-G * DZ / (RD * t_v)))
    qv.append(mixingRatio(temperature[k], pressures[k]))
  theta = [t * (P0 / p) ** (RD / CP) for t, p in zip(temperature, pressures, strict=True)]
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
