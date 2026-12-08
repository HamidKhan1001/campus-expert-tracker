# Changelog

All notable changes are listed here. The format follows [Keep a Changelog](https://keepachangelog.com/en/1.1.0/).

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
