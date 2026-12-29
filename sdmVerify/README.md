# sdmVerify

The Python package of the workflow (`python3 -m sdmVerify`, or the `sdmverify` command at the
repository root).

| Entry | Contents |
|---|---|
| `__init__.py` | package description and version |
| `__main__.py` | entry point |
| `cli.py` | commands: `info`, `cycle new`, `cycle retry`, `tick`, `status`, `reduce`, `plot`, `figures`, `report`, `baseline save`, `gold save` |
| `config.py` | environment variables, machine profiles and cases |
| `cycleState.py` | steps of a cycle per machine, state files, tick lock |
| `erfSource.py` | `ERF` commit, clone with submodules, cycle manifest |
| `goldFiles.py` | the workflow's own gold set of the ERF regression tests, from a clean layer-1 run |
| `schedulers/` | one module per scheduler: job scripts, submission, job states |
| `steps/` | the step graph and one module per step kind |
| `tick.py` | new cycles; one tick of one machine |
| `logScan.py` | screen output: completion, NaN and abort markers, profiler times, memory |
| `reduction.py` | reducing a run to its metrics; loading reduce.py and plot.py of a case; readers for the case reducers |
| `binModel.py` | Bott (1998) flux method for the stochastic collection equation |
| `coalescenceReference.py` | writes `reference.txt` of the Hall and Long coalescence cases with ERF's kernel and fall speed |
| `acceptance.py` | reference, invariant, baseline and ensemble tests; performance history |
| `baselines.py` | baseline epochs and the cross-machine check |
| `plots.py` | figures of the results pages and the case pages |
| `caseFigures.py` | figures of the case pages of the guide, from the members of a cycle |
| `report.py` | `status.json` and the results pages |
