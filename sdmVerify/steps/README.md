# Steps

The step graph of a cycle on one machine and one module per step kind. Each module has
`start(ticker, step)`; the kinds that run as jobs also have `finish(ticker, step, failed_jobs)`.

| Entry | Contents |
|---|---|
| `__init__.py` | `buildGraph`: the steps and their dependencies; `stepModule(kind)` |
| `common.py` | directories of a cycle (`Paths`), member seeds, calls of `scripts/` |
| `source.py` | clone `ERF` at the cycle's commit (in the tick) |
| `build.py` | build `ERF` with its tests (job) |
| `layer1.py` | SDM tests of the `ERF` test suite against the gold files (job) |
| `smoke.py` | short run of a layer-3 case (job) |
| `run.py` | members of a case, reduced to metrics (jobs) |
| `accept.py` | acceptance tests; one rerun with more members after an orange result (in the tick) |
