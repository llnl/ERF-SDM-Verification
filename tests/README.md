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
| `test_reduction.py` | shared readers of the case reducers: input decks, spectra, diagnostic lines |
| `test_report.py` | the summary that the front page of the docs includes |
| `test_sweep.py` | cases with a sweep: one run per point, judged on every point |
| `test_binModel.py` | the bin model against the analytic Golovin solution; mass conservation |
| `__init__.py` | makes the tests a package, so that they can share helpers |
| `test_goldFiles.py` | the workflow's own gold set from a layer-1 run |
| `test_caseFigures.py` | figures of the case pages from synthetic members; plot.py listing; axis labels |
| `test_layer1.py` | layer-1 judgement: a crashed regression test fails the step, a failed unit test does not |
