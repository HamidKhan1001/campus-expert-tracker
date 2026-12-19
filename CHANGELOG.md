# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

## [0.4.0] - 2026-12-19

### Changed
- The tracker is now written in Go instead of Python. It is one program file with no runtime to install, and still uses only the standard library. The command, the options, the page and the summary file (`campus-expert-tracker/v1`) are the same, so existing summary files still work in the dashboard.
- Install with `go install github.com/HamidKhan1001/campus-expert-tracker/cmd/campus-tracker@latest`, or build it with `go build ./cmd/campus-tracker`.
- Word counting now counts letters and digits in any script, so answers written in Urdu or Pashto are counted too.
- `--demo` removes its temporary sample repo when it finishes.
- A bad command line now prints the usage text.

### Removed
- The Python package, `tracker.py`, `pyproject.toml` and the Python tests. `pip install` no longer works.

## [0.3.0] - 2026-12-08

### Changed
- The single script is now a proper package in `src/campus_tracker/`, one small module per job, with no global state. `python3 tracker.py` still works.
- It is installable: `pip install git+https://github.com/HamidKhan1001/campus-expert-tracker.git` gives you a `campus-tracker` command, and `python -m campus_tracker` works too.
- The page is now written to `~/.campus-tracker/` by default (change with `CAMPUS_TRACKER_HOME` or `-o`), so it can never land inside your training repo.
- Tests are split by area (29 tests, up from 19).

### Added
- `ARCHITECTURE.md`, an `examples/` folder with a sample summary, `pyproject.toml`, `.editorconfig`, `Makefile`, `CODEOWNERS` and Dependabot for the CI actions.

## [0.2.1] - 2026-12-08

### Added
- `--doctor` checks Python, Git, the GitHub CLI and your login, and says how to fix what is missing.
- Tests for every GitHub failure case.

### Fixed
- The tracker no longer breaks, and gives a clear message with a next step, when `gh` is not installed, not logged in, logged in as the wrong account, offline, slow, or the repo has no GitHub remote. Everything except the pull request line never needed GitHub.
- It crashed with a confusing error on Python 3.8, which is the system Python on some Macs. It now runs on 3.8 as well.
- A friendly message if Git itself is missing.

## [0.2.0] - 2026-12-08

### Added
- `--demo` mode that builds a sample repo, so anyone can try the tracker without being a trainee.
- `--export FILE` to write a statuses-only summary that never contains answers.
- Cohort dashboard (`docs/admin.html`) that loads summary files in the browser and shows cohort progress, completion by module, and a searchable, sortable, downloadable table.
- Daily progress history, with `--no-history` to skip it.
- `--no-pr` to skip the GitHub lookup, and `--version`.
- Unit tests and a CI workflow.
- PRIVACY, CONTRIBUTING, CODE_OF_CONDUCT and SECURITY documents, issue templates, and a full step-by-step README.

### Changed
- The tracker finds your repo from where you run it and reads the repo name from git, so it works for any trainee.

## [0.1.0] - 2026-12-05

### Added
- First version: reads a training repo, marks each exercise Not started, Draft or Ready, reads the pull request through the GitHub CLI, and writes a GitHub-style HTML page.
