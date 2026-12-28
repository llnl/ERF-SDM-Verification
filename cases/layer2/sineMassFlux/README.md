# sineMassFlux

One-dimensional kinematic warm-rain column, after the kinematic driver of Shipway and Hill (2012),
https://doi.org/10.1002/qj.1913: a half-sine mass flux of 600 s lifts moist air in a 2975 m
column that holds ammonium sulfate aerosol (5e7 m-3, 128 super-droplets per cell). The member runs
two points: `cond`, condensation and evaporation only for 1200 s, with theta nudged to the sounding;
and `coal`, with Hall-kernel coalescence and sedimentation for 3600 s, without theta nudging, so
that the cloud is deep enough to rain. The water paths, cloud and rain profiles, mean radius,
droplet number and surface precipitation are compared with the baseline ensemble.

| Entry | Contents |
|---|---|
| `case.yaml` | resources, the two points of the sweep, members and metrics |
| `inputs` | ERF input deck of the condensation point |
| `input_sounding` | potential temperature and vapour of the initial column |
| `reduce.py` | water paths, profiles and surface precipitation of one member |
