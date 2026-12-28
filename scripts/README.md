# Scripts

Small shell scripts that the jobs run, one task each. `sdmverify tick` writes the job scripts:
a scheduler header, `source machines/{machine}/env.sh`, then calls to these scripts.

| Entry | Contents |
|---|---|
| `buildERF.sh` | configure (with `machines/{machine}/erf.cmake`) and build ERF with its tests |
| `runCtests.sh` | the ERF tests whose names match a regular expression, with JUnit output |
| `runMember.sh` | one member, or one segment of a chained member, through `machines/{machine}/launch.sh` |
| `reduceMember.sh` | reduce a member to its metrics and delete its run directory |
| `tick.sh` | load the machine's environment and advance the active cycle (periodic trigger) |
