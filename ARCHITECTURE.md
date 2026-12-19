# Architecture

A short tour for contributors. The tool is small on purpose: it reads a repo, decides a status per exercise, and writes a page. Nothing is uploaded and nothing in the training repo is changed.

## How a run works

```
cli.go  ->  checks.go   decide Ready / Draft / Not started per exercise (reads files and git)
        ->  github.go   pull request, repo name, branch (git and the gh CLI; never fails)
        ->  report.go   counts and the shareable summary
        ->  history.go  one small snapshot per day
        ->  render.go   build the HTML page (pure string building)
```

## The modules

| File (in `internal/tracker/`) | Job |
| --- | --- |
| `config.go` | The module list, thresholds and the summary schema name. The first place to look when the training changes. |
| `checks.go` | Word counting, leftover template parts, comparing a file with its first-commit template, and the status of each exercise. |
| `github.go` | Everything that talks to git or `gh`. Each failure becomes a plain message plus a next step. |
| `report.go` | `Summarize` (counts) and `BuildExport` (the file you may share). |
| `history.go` | The daily history file. |
| `render.go` | The HTML page. No files and no network. |
| `demo.go` | Builds the sample repo for `--demo` and the tests. |
| `doctor.go` | The `--doctor` checks. |
| `cli.go` | Options and the order things happen in. The only module that writes output files. |

There is almost no global state. Functions that look at a repo are given its path. The two exceptions are `runCmd` and `lookPath` in `github.go`, which tests replace so they never need a real GitHub login. `cmd/campus-tracker/main.go` only calls `tracker.Run`.

## Rules the code follows

1. **Read-only.** Nothing in the training repo is created, changed or deleted.
2. **Local.** The only network call is `gh` asking about your pull request, and `--no-pr` turns that off.
3. **Never crash on GitHub.** A missing or logged-out `gh`, a wrong account or no network must give a message, not a crash.
4. **No answers leave the repo.** The summary file has statuses and counts only. There is a test for this.
5. **Standard library only.** No dependencies to download, and one program file to run.

## The dashboard

`docs/admin.html` is one static page with no build step. It reads summary files in the browser and builds its page with text nodes, so values from a file can never run as code. The module list there (`MODS`) must match `config.go`.

## The summary file

Defined in `BuildExport` in `report.go`, named by `Schema` in `config.go`. Change the schema name if you change the shape, and keep the dashboard able to read the old one if you can.

## Tests

The tests sit next to the code, split by area: `checks_test.go`, `github_test.go` (every GitHub failure, with fakes), `cli_test.go` (end to end on the demo repo). Run them with `go test ./...`. CI runs them on Linux, macOS and Windows.

## Adding a feature

1. Put the logic in the module that owns the job, or add a small new module.
2. Wire it up in `cli.go`.
3. Add a test, update the README and the changelog.
