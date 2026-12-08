# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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
