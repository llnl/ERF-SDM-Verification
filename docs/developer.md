# Adding a case or a machine

## A case

1. Make `cases/layer{n}/{case}/` with the ERF input deck and the files it reads.
2. Write `case.yaml`:

   ```yaml
   layer: 2
   description: one line
   processes: [coalescence]
   stochastic: true
   inputs: inputs                       # ERF input deck in the case directory
   erf_options: ""                      # ERF options added to every run
   members: {baseline: 50, test: 5, rerun: 10}
   segments: 1                          # chained jobs per member
   smoke_steps: 0                       # steps of the smoke run of each sweep point (layer 3)
   smoke_growth: 2                      # factor on the smoke cost per step in the projected run time
   blocks_layer3: true                  # false: a layer-2 run that layer 3 does not wait for
   resources:                           # machines without an entry skip the case
     dane: {nodes: 1, ranks: 32, walltime: "00:30:00", erf_options: "amr.max_grid_size=4"}
   metrics:
     - name: mean_radius
       kind: series                     # scalar, profile, series or spectrum
       test: ensemble                   # reference, invariant, baseline or ensemble
       coordinate: t
       label: mean radius (um)
   ```

   `ranks` defaults to a full node per node, and `erf_options` under a machine are added to the
   case's `erf_options` on that machine (a domain decomposition that suits it). A case that
   needs several runs per member (a scan of radius, temperature or humidity) lists them under
   `sweep`, a mapping from point name to the ERF options of that point; each member then runs
   every point in its job, and `sdmVerify.reduction.sweepRuns` gives the reducer the run
   directory and screen output of each point. With `split_sweep: true` each point of a member
   runs as its own job, all at once, for points too long to share one job, and a one-node job
   that starts when they have all ended reduces the member (`reduce_walltime` under the machine,
   default 1 h). Under the machine, `point_walltime` maps a point to its own walltime, and
   `point_segments` maps a point that needs more than one job to a count of chained jobs; such a
   point writes a checkpoint every `checkpoint_interval` steps (default 1000), and each later job
   restarts from the newest checkpoint that the job before finished writing. `points_per_job`
   under the machine runs one point of that many members side by side in one job, so that a run on
   one GPU does not hold a four-GPU node alone; the machine's profile must allow it
   (`concurrent_runs`), and the runs must fit in the job's nodes together; the job sets
   `ERF_SDM_VERIF_CONCURRENT_RUNS` to the number of its runs for `launch.sh`. A case with
   a sweep has one segment. `peak_super_droplets` gives the largest super-droplet count of a run
   (for a case whose injection outgrows its initial super-droplets); with the machine's
   `arena_safety` it sizes the AMReX arena of every run. A metric with
   a `reference`, `invariant` or `baseline` test also gives `tolerance`, `reference` (the first
   two) and, for a quantity whose natural reference is zero, `scale` ([acceptance](acceptance.md)).
   `value_limits` (`[lower, upper]`) fixes the value axis of the figure of a curve metric (of the
   difference from the reference for an `invariant` metric); the caption then says whether values
   lie off the axis.
3. Write `reduce.py` with `reduce(run_dir, log_path)` (run directory and screen output of the run),
   which returns a dictionary from metric name (and coordinate name) to a NumPy array.
   `sdmVerify.reduction` has readers for plotfiles, tables, spectra and input decks. Besides the
   metrics, it may return physical quantities for the case page (the quantity behind a deviation
   metric and its reference curve), which the `figures` list of `case.yaml` plots
   (`sdmVerify/caseFigures.py` gives the format).
4. Optionally write `plot.py` with `figures(run_dir, log_path, out_dir)`, which draws the
   pictures that need the plotfiles (a time-height plot, a slice, an animation) for the first
   member of every cycle and returns a list of (file name, caption).
5. Add the case to the table of `docs/cases.md`, to the table and toctree of its group page
   (`docs/cases/{group}.md`, for example `coalescence.md`; a new group also goes into the toctree of
   `docs/cases.md`), write its page `docs/cases/{case}.md`, and add it to the table of the layer's
   `README.md`.
6. After a cycle has run the case, `sdmverify figures --case {case}` writes its figures and their
   figure blocks; copy them to `docs/cases/figures/` and run `tools/docs/includeCaseFigures.py`,
   which adds the Figures section to the page.

### The layer-1 case

`cases/layer1/sdmRegression/` selects the SDM tests of the ERF test suite (`ctest_regex`) and
describes them for the docs:

- `tests.yaml` has the groups of the regression tests, and the group, processes, a description and
  the pass criterion of each regression test, and the suites and description of each unit-test
  group. A test that it does not describe goes to a group "Other tests".
- `ctest_environment` maps variables to values that the layer-1 job exports before CTest
  (`{results}` is the case's results directory, `{case}` its directory). The unit tests that
  write curves for the docs (deposition, fall speed) read them; without them they are skipped.
- `curves.py` draws those curves with their references (`figures(results, plots, out_dir)`) and
  writes the input of the melting fall-speed curves (`python3 curves.py`).
- `sdmverify figures --case sdmRegression` writes, from the state, `ctest.xml` and `ctest.json` of
  every machine and the ERF sources of the cycle, a page per regression test, a page per
  unit-test group, the group pages, `summary.md` and `toc.md`; copy the directory to
  `docs/cases/sdmRegression/`.

## A machine

Copy the directory of a machine with the same scheduler under `machines/{name}/` and edit its
four files: `profile.yaml` (scheduler, ranks and GPUs per node, batch queue and its limits, job
options, ERF run options, build settings), `env.sh` (modules and variables), `erf.cmake` (GPU
backend and the MPI launcher of CTest) and `launch.sh` (launch line). A machine with another
scheduler needs a module in `sdmVerify/schedulers/` with a class `Scheduler` derived from
`base.Scheduler`.
