# Tests

Unit tests of the package (`python3 -m pytest tests`). They need no scheduler and no `ERF`.

| Entry | Contents |
|---|---|
| `conftest.py` | shared fixtures: a temporary site, machine and case |
| `test_config.py` | reading profiles, site files and cases; queue choice |
| `test_scheduler.py` | Slurm and Flux job scripts |
| `test_tick.py` | a tick with a fake scheduler: job scripts of every step kind |
| `test_cycleState.py` | step graph, skips, state files, tick lock |
| `test_acceptance.py` | colours of the acceptance tests on synthetic ensembles |
| `test_logScan.py` | completion, failure markers and profiler times in screen output |
