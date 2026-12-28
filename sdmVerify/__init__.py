"""! @file __init__.py
@brief Verification workflow for the super-droplet method (SDM) in ERF.

A cycle tests one ERF commit on every machine in three layers: the SDM regression tests of the
ERF test suite, 0D/1D process tests, and 2D/3D simulation tests. The package reads the
environment, the machine profiles and the cases (config), keeps the state of each cycle
(cycleState), runs the steps of a cycle (steps, one module per step kind) through the
schedulers (schedulers, one module per scheduler), advances a cycle (tick), reduces run output
to metrics (reduction), applies the acceptance tests (acceptance) and writes the results pages
(report).
"""

## Version of the workflow, recorded in every manifest.
__version__ = "0.1.0"
