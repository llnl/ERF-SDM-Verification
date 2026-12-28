# Baselines

Reduced baseline ensembles, one directory per machine. An epoch of a case is
`{machine}/{case}-e{NNN}.npz` (every metric of every member) with its record
`{machine}/{case}-e{NNN}.yaml` (`ERF` commit, cycle, date, member seeds, sign-off).
Acceptance uses the newest epoch whose `signed_off_by` is set.

| Entry | Contents |
|---|---|
