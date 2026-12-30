# Results pages

Written by `sdmverify report` for the latest cycle and replaced in place by each report:
`summary.md` (included by the front page `../index.md`), one page per case, `figures/` and
`status.json` (copied to the root of the site, where the front page reads it at view time).

| Entry | Contents |
|---|---|
| `README.md` | this file |
| `summary.md` | summary table of the latest cycle and the steps that did not pass |
| `{case}.md` | acceptance results of one case per machine, with figures |
| `figures/` | figures of the case pages: test members over the baseline |
| `status.json` | state, colour and message of every step on every machine |
