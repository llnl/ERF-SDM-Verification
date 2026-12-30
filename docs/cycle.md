# How a cycle runs

A cycle tests one ERF commit on every machine. `sdmverify cycle new` resolves the ref (by
default the `development` branch) to a commit, writes the manifest and makes the cycle the
active one. Each tick then advances the cycle on its machine. `--cases a,b` limits a cycle to the
named cases (for example the baselines of the cases whose test runs have passed).

Several cycles may run at once: `tick`, `cycle add`, `cycle cancel`, `cycle retry` and `gold save`
act on the active cycle, or on the cycle given by `--cycle {id}`. Cycles of one commit share the
build and keep their runs and results apart; a cycle whose build step comes while another cycle's
build job of that commit is queued or running waits for it. A baseline cycle leaves out layer 1,
whose CTest runs in the shared build directory. A change of the gold-file directory changes the
build key, so the next build step rebuilds in place: change it, and run `cycle retry --redo build`,
only when no job of another cycle on that commit is queued or running.

## Steps

| Step | Where | What |
|---|---|---|
| `source` | tick | clone ERF at the commit, with its submodules |
| `build` | job | configure and build ERF with its tests; a later cycle on the same commit reuses the build when its key (machine CMake files, gold-file directory) matches |
| `layer1` | job | SDM regression tests of the ERF test suite against the gold files, and its SDM unit tests |
| `smoke/{case}` | job | a short run of each layer-3 case |
| `run/{case}` | job | the members of a layer-2 or layer-3 case, each reduced to its metrics |
| `accept/{case}` | tick | acceptance tests on the metrics |

A step starts when every step it depends on is done. Layer-2 runs wait for `layer1` (which fails
only when a regression test crashes; a failed unit test makes it red but done); layer-3
runs wait for their smoke run and for every layer-2 run, but those of cases with
`blocks_layer3: false` (runs that take days, such as the ice shaft). The smoke run runs every
sweep point of the case for `smoke_steps` steps. It also projects the time of each point's full
run: its time per step (the inclusive profiler time of `ERF::Evolve()` over the steps it ran),
times the steps of the full run (`max_step`, or `stop_time` over `erf.fixed_dt` when fewer) and
the growth factor `smoke_growth` (default 2, for the cost of clouds and rain that the first steps
lack). The jobs of a point allow its walltime times its segments, less the steps that each restart
repeats since its last checkpoint; without `split_sweep`, one job runs every point of
`members_per_job` members in turn. A projection above what the jobs allow fails the smoke step, so
that no run job ends at its walltime; the message gives both numbers. The final plotfile and the
start-up of the time loop are spread over the few smoke steps, so the projection errs high. A step whose dependency failed is
skipped and shown grey. After a fix (a module, a machine file), `sdmverify cycle retry <step>`
makes a failed or skipped step pending again on the machine, with the steps it skipped, and the
next tick submits it. With `--keep-points`, a run step of a case with `split_sweep` keeps the points
of each member that ran cleanly and whose run directories are still there (a member whose
reduction failed keeps its run directory), and it keeps whole every member that ran cleanly and was
reduced (its metrics are written and its run directory is gone); use it only when the deck of those points has not
changed. With `--redo`, a done step is redone too, with every step after it (for example the build
after a change of the CTest launcher in the machine file). With `--alone`, a done step is redone and
the steps after it keep their state, for a change that only adds to what the step writes (for
example layer 1 after a new curve in `ctest_environment`). `sdmverify cycle cancel <step>` cancels
the jobs of a submitted step and marks it failed, for a step whose jobs run an outdated deck; a
`retry` then submits it again. `sdmverify cycle add <case>...` adds new cases to the active cycle,
whose steps the next tick of each machine adds.

The gold files of layer 1 come from `ERF_SDM_VERIF_GOLD_FILES`. After a cycle whose layer-1 tests
all ran cleanly, and whose layer-2 cases pass, `sdmverify gold save` copies the plotfile of each
test from that cycle's build into `$ERF_SDM_VERIF_PATH/goldFiles/{ERF commit}/{machine}`; pointing
`ERF_SDM_VERIF_GOLD_FILES` there makes later cycles compare with that commit and toolchain.

The gate between layers is completion: a layer starts on a machine once the previous one has
built and run there without a crash or a NaN. A failed comparison does not stop the cycle; a
layer-1 test that differs from its gold file is orange.

## Members and seeds

The members of a case differ by the ERF random seed `erf.random_seed`. ERF seeds rank `r` of a
run with `seed + r + 1`, so consecutive seeds would share random streams between ranks of
different members. Member seeds are therefore spaced by 1000, more than the rank count of any
run, and test members use seeds that no baseline member uses. Every member run also sets
`erf.fix_random_seed=0`, since a fixed seed (as in the ERF regression decks) takes precedence
over `erf.random_seed`.

The host seed `seed + r + 1` drives the super-droplet coalescence pair shuffles. The device
seed, which drives the initial super-droplet sampling and the coalescence acceptance draws, is
`1234567 seed + 12345` on every rank. On GPUs, where these draws run on the device, the boxes
of one run therefore start with identical super-droplets. A check with the Golovin case (four
boxes of 8 x 8 x 8 cells on four GPUs, one seed) gave the following.

| Machine | Identical masses, step 0 | Identical masses, step 10 | Cell-water correlation, step 0 | Cell-water correlation, step 10 |
|---|---|---|---|---|
| Dane (4 CPU ranks) | 0 % | 0 % | 0.01-0.03 | 0.02-0.03 |
| Matrix (4 GPUs) | 100 % | 5-19 % | 1.000 | 0.999 |
| Tuolumne (4 GPUs) | 100 % | 5-15 % | 1.000 | 0.999 |

Identical masses are the fraction of super-droplets of a box whose sorted masses equal those
of the first box; the correlation is that of the water per cell with the first box.

In the Golovin case, which has no flow, the boxes drift apart only through coalescence. A
multi-GPU run of a 0D or 1D case is thus a set of correlated copies of one box, and the member
spread of domain means on Matrix and Tuolumne is larger than on Dane, by up to the square root
of the box count. In 2D and 3D cases the flow differs between boxes, and the effect is weaker. Members stay independent, and
each machine is compared only with its own baseline, so the tests are consistent; spreads of
different machines are not comparable.

Each run job runs its members one after the other (`scripts/runMember.sh`), reduces each to an
`.npz` file of metrics and deletes its run directory (`scripts/reduceMember.sh`). A case with `segments` larger than 1 runs each member
as a chain of jobs that restart from the newest checkpoint.

## Files

| Path | Contents |
|---|---|
| `{results_dir}/current` | id of the active cycle |
| `{results_dir}/cycles/{cycle}/manifest.yaml` | ERF commit, submodule commits, workflow commit, hashes of the profiles and cases |
| `{results_dir}/cycles/{cycle}/state.{machine}.json` | steps of the machine: state, colour, jobs, message |
| `{results_dir}/cycles/{cycle}/{machine}/{case}/` | metrics (`m000.npz`, ...), screen output (`m000.log`, ...), `accept.json` |
| `{results_dir}/cycles/{cycle}/{machine}/jobs/` | job scripts and scheduler output |
| `{scratch}/sources/ERF-{sha}/` | ERF clone of the commit |
| `{scratch}/builds/{machine}/{sha}/` | ERF build |
| `{scratch}/runs/{cycle}/` | run directories, deleted after reduction |

## Results pages

`./sdmverify report --cycle {cycle} --out {dir}` writes the results pages of a cycle, finished or
still running, on any machine that sees `{results_dir}`: `summary.md`, one page per case,
`figures/` and `status.json`. They hold metrics, colours, step messages (with paths cut to their
last component) and figures, and no screen output. To publish them, replace the generated files in
`docs/results/` of a clone with the new ones and push; Read the Docs rebuilds the front page.
A figure drawn again from the same data with the same Python environment is byte-identical, so of
the figures a publication adds to the git history only those whose data or labels changed (about
1.4 MB packed when all of them change). Publish from one machine, when a verdict changes, at most
once a day, and once when the cycle ends.
