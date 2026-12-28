# Before the first public release

- Licence file, and an SPDX header on every source file.
- Read the Docs builds on every push: the webhook of the Read the Docs project
  `erf-sdm-verification` is not yet on the repository, so builds are started by hand.
- Publishing from the machines: whether a deploy key may push `status.json` and the results
  pages, and to which branch.
- Which outputs may be published: the results pages hold metrics, colours and figures; screen
  output of the runs is linked only in copies that stay on the machines.
- Git trailers of the history.
