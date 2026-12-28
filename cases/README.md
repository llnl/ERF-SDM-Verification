# Cases

One directory per case, grouped by layer. A case directory holds `case.yaml` (description,
processes, resources per machine, members, metrics and their tests), the `ERF` input deck and
the files it reads, and, for layers 2 and 3, `reduce.py`, whose function
`reduce(run_dir, log_path)` returns the metrics of one run. A machine without an entry under `resources` skips the case.

| Entry | Contents |
|---|---|
| `layer1/` | SDM tests of the `ERF` test suite against gold files |
| `layer2/` | 0D and 1D process cases |
| `layer3/` | 2D and 3D cloud cases |
