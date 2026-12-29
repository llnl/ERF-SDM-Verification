# sdmRegression

The SDM tests of the `ERF` test suite against the gold files of each machine.

Described in the guide: `docs/cases/sdmRegression.md`, with a page per test under `docs/cases/sdmRegression/`.

| Entry | Contents |
|---|---|
| `case.yaml` | CTest selection, time limit per test, variables of the curve-writing unit tests, resources per machine |
| `tests.yaml` | Groups and descriptions of the regression tests and unit-test groups, for the docs pages |
| `curves.py` | Figures of the curves that unit tests write, with their references; writes `meltingFallSpeedInput.csv` |
| `meltingFallSpeedInput.csv` | Melting particles whose fall speed `TerminalVelocityScalar.EvalFromCsv` evaluates |
