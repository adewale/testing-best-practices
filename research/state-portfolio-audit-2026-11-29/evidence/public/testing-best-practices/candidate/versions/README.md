# Restore the reviewed source

The research included two local working-tree revisions. A full SHA-256 manifest identifies the original candidate, and a separate manifest identifies the later files used for the targeted repair checks. Each can be recovered from a public Git commit and a small patch. The second uses a later public commit as a convenient reconstruction base. The review time and original branch head remain in its manifest.

From this directory, run `python restore.py candidate /new/path/candidate` or `python restore.py followup /new/path/followup`. To use an existing local clone, append `--base-repo /path/to/testing-best-practices`. Each command verifies the patch, manifest and every recorded file digest, then prints the directory available to the replay scripts.

| Review | Files verified | Public reconstruction base | Reproducible inputs |
|---|---:|---|---|
| Original candidate | 2,029 | [a14d353](https://github.com/adewale/testing-best-practices/commit/a14d3531f5a501a22ba0999594056dad78249179) | [Manifest](candidate/source-manifest.json) · [Delta](candidate/source.patch) |
| Revised controls | 473 | [aef4f87](https://github.com/adewale/testing-best-practices/commit/aef4f87ff3806aa3336d9131df307a55ef3e2c3a) | [Manifest](followup/source-manifest.json) · [Delta](followup/source.patch) |
