# Architecture

A short tour for contributors. The tool is small on purpose: it reads a repo, decides a status per exercise, and writes a page. Nothing is uploaded and nothing in the training repo is changed.

## How a run works

```
cli.py  ->  checks.py   decide Ready / Draft / Not started per exercise (reads files and git)
        ->  github.py   pull request, repo name, branch (git and the gh CLI; never raises)
        ->  report.py   counts and the shareable summary
        ->  history.py  one small snapshot per day
        ->  render.py   build the HTML page (pure string building)
```

## The modules

| Module | Job |
| --- | --- |
| `config.py` | The module list, thresholds and the summary schema name. The first place to look when the training changes. |
| `checks.py` | Word counting, leftover template parts, comparing a file with its first-commit template, and the status of each exercise. |
| `github.py` | Everything that talks to git or `gh`. Each failure becomes a plain message plus a next step. |
| `report.py` | `summarize` (counts) and `build_export` (the file you may share). |
| `history.py` | The daily history file. |
| `render.py` | The HTML page. No files and no network. |
| `demo.py` | Builds the sample repo for `--demo` and the tests. |
| `doctor.py` | The `--doctor` checks. |
| `cli.py` | Options and the order things happen in. The only module that writes output files. |

There is no global state. Functions that look at a repo are given its path.

## Rules the code follows

1. **Read-only.** Nothing in the training repo is created, changed or deleted.
2. **Local.** The only network call is `gh` asking about your pull request, and `--no-pr` turns that off.
3. **Never crash on GitHub.** A missing or logged-out `gh`, a wrong account or no network must give a message, not a traceback.
4. **No answers leave the repo.** The summary file has statuses and counts only. There is a test for this.
5. **Standard library only.** No dependencies to install.

## The dashboard

`docs/admin.html` is one static page with no build step. It reads summary files in the browser and builds its page with text nodes, so values from a file can never run as code. The module list there (`MODS`) must match `config.py`.

## The summary file

Defined in `report.build_export`, named by `config.SCHEMA`. Change the schema name if you change the shape, and keep the dashboard able to read the old one if you can.

## Tests

`tests/` is split by area: `test_checks.py`, `test_github.py` (every GitHub failure, with mocks), `test_cli.py` (end to end on the demo repo). Run them with `python3 -m unittest discover -s tests`. CI runs them on Linux, macOS and Windows.

## Adding a feature

1. Put the logic in the module that owns the job, or add a small new module.
2. Wire it up in `cli.py`.
3. Add a test, update the README and the changelog.
