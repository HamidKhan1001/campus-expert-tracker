# Campus Expert training tracker

An unofficial, open source progress tracker for the GitHub Campus Expert training.

It looks at your own training repo and builds a page you can open in your browser: which of the six exercises are not started, in draft or ready, what is left, and what your pull request is doing. If you choose, it can also write a small summary file, and a cohort dashboard can load those files to show progress across a group.

Everything runs on your own computer. Nothing is uploaded.

- **Guide page:** https://hamidkhan1001.github.io/campus-expert-tracker/
- **Cohort dashboard:** https://hamidkhan1001.github.io/campus-expert-tracker/admin.html
- **License:** MIT

> This is a community project. It is not made, owned or endorsed by GitHub. GitHub and Campus Expert are trademarks of GitHub, Inc. Using it is optional, and it never replaces your reviewer: only the program manager decides what is approved.

## Contents

- [What it does](#what-it-does)
- [What it does not do](#what-it-does-not-do)
- [Try it in one minute (no training repo needed)](#try-it-in-one-minute-no-training-repo-needed)
- [Setup, step by step](#setup-step-by-step)
- [Using it](#using-it)
- [Sharing your progress (optional)](#sharing-your-progress-optional)
- [The cohort dashboard](#the-cohort-dashboard)
- [The summary file format](#the-summary-file-format)
- [How each status is decided](#how-each-status-is-decided)
- [Privacy](#privacy)
- [Troubleshooting](#troubleshooting)
- [Known limits](#known-limits)
- [Roadmap](#roadmap)
- [Project layout](#project-layout)
- [Contributing](#contributing)

## What it does

- Reads the files in the `submissions/` folder of your training repo, on your machine.
- Marks each exercise as **Not started**, **Draft** or **Ready**.
- Shows what is left, including the review step in Module 7.
- Asks GitHub (through the GitHub CLI) about your pull request from `submissions` to `main`.
- Keeps a small daily history so you can see your progress over time.
- Can write a **statuses-only summary file** (`--export`) that you may share.
- Comes with a **cohort dashboard** that reads those summary files in the browser.

## What it does not do

- It does not judge your answers. It checks structure and length only, so "Ready" means the file looks finished, not that it is good.
- It does not replace your reviewer.
- It does not upload anything and has no server. The only network call is the GitHub CLI asking GitHub about your own pull request, and you can turn that off with `--no-pr`.
- It does not change anything in your training repo. It only reads.
- It does not read other people's repos. The dashboard only sees files that trainees hand over themselves.

## Try it in one minute (no training repo needed)

You do not have to be a trainee or a member of any organization. Demo mode builds a throwaway sample repo and runs the tracker on it, so you can see every status.

```
git clone https://github.com/HamidKhan1001/campus-expert-tracker.git
cd campus-expert-tracker
go run ./cmd/campus-tracker --demo
```

This needs [Go](https://go.dev/dl/) 1.21 or newer. It prints where it wrote the page (a file called `tracker.html` in a `.campus-tracker` folder in your home folder). Open it in your browser.

The tracker also works on **any** git repo that has a `submissions/` folder with the six module folders, so you can make a test repo of your own.

## Setup, step by step

You need Go and Git. The GitHub CLI is optional.

### 1. Go 1.21 or newer

```
go version
```

If it is missing, install it from [go.dev/dl](https://go.dev/dl/). The tracker uses only the standard library, so there is nothing else to download. Go is only needed to build the tracker, not to run it afterwards.

### 2. Git

```
git --version
```

Get it from [git-scm.com](https://git-scm.com/downloads) if needed.

### 3. The GitHub CLI (optional)

Only used for the pull request line. Without it, everything else still works.

```
gh --version
gh auth login
gh auth status
```

Install it from [cli.github.com](https://cli.github.com/). `gh auth status` should show the same account you use for the training. If you have several accounts, `gh auth switch` picks the right one.

### 4. Get the tracker

Pick one way. Both give you the same tool.

**Option A: install it (gives you a `campus-tracker` command)**

```
go install github.com/HamidKhan1001/campus-expert-tracker/cmd/campus-tracker@latest
campus-tracker --version
```

The command is put in `$(go env GOPATH)/bin` (usually `~/go/bin`). If your terminal says the command is not found, add that folder to your `PATH`.

**Option B: clone it and build one file**

```
git clone https://github.com/HamidKhan1001/campus-expert-tracker.git
cd campus-expert-tracker
go build -o campus-tracker ./cmd/campus-tracker
```

Clone it somewhere that is **not** inside your training repo. This makes a single program file (`campus-tracker`, or `campus-tracker.exe` on Windows). Run it by its path wherever the examples below say `campus-tracker`, for example `/path/to/campus-expert-tracker/campus-tracker`.

## Using it

Go into your training repo and run:

```
cd path/to/trainee-26-yourname
campus-tracker
```

Or pass the path:

```
campus-tracker ~/trainee-26-yourname
```

The page is written to `~/.campus-tracker/tracker.html`, outside your training repo on purpose, so it can never end up in your pull request. Change the place with `CAMPUS_TRACKER_HOME` or `-o`. Run it again for a fresh view, because the page is a snapshot.

| Option | What it does |
| --- | --- |
| `repo` | Path to your training repo. Default: the current folder. |
| `-o FILE`, `--out FILE` | Where to write the HTML page. |
| `--export FILE` | Also write a statuses-only JSON summary you may share. |
| `--no-pr` | Do not ask GitHub about your pull request. |
| `--no-history` | Do not keep the daily progress history. |
| `--demo` | Run on a made-up sample repo. |
| `--doctor` | Check Git and your GitHub login, and say how to fix what is missing. |
| `--version` | Print the version. |

The daily history is kept in a small file called `tracker-history-<repo>.json` next to the HTML page, in `~/.campus-tracker`. Delete it any time.

## Sharing your progress (optional)

If a program manager, mentor or study group asks to see where you are, you can give them a summary file instead of access to your repo:

```
campus-tracker --export my-progress.json
```

The file contains your repo name, a status per exercise, word counts and the state of your pull request. **It never contains your answers.** Open it in a text editor before you send it, so you know exactly what you are sharing. Sharing is always your choice.

## The cohort dashboard

For whoever collects the summary files, there is a dashboard page that runs entirely in the browser:

1. Open the [dashboard](https://hamidkhan1001.github.io/campus-expert-tracker/admin.html) (or `docs/admin.html` from a clone).
2. Drop in the `.json` files, or click **Load sample data** to look around first.
3. See the cohort at a glance: number of trainees, average progress, how many have finished, how many have not started, and how many have a pull request open.
4. See completion by module, and a table of trainees you can search, filter, sort and download as CSV.

The page reads the files on your computer and keeps them in memory only. There is no upload and no storage, and closing the tab clears everything. If two files have the same repo, the newer one replaces the older one.

This is deliberately an **opt-in** design. A dashboard that reads everyone's private repos would need organization-level access and everyone's consent, which a community tool should not ask for. If the program ever wants a fully automatic dashboard, that is a decision for the program managers and the trainees.

## The summary file format

```json
{
  "schema": "campus-expert-tracker/v1",
  "tool_version": "0.2.0",
  "generated": "2026-12-08T18:17:37+00:00",
  "trainee": { "repo": "trainee-26-demo", "owner": "" },
  "summary": { "ready": 1, "draft": 1, "not_started": 4, "percent": 17 },
  "modules": [
    { "id": "01-introduction", "title": "Introduction", "status": "Ready", "words": 400 }
  ],
  "pull_request": { "state": "OPEN", "text": "PR #1 is open" }
}
```

`status` is one of `Ready`, `Draft` or `Not started`. The `schema` value changes if the format changes in a way that breaks older readers.

## How each status is decided

For each exercise file the tracker compares your version with the original template from the first commit of your repo.

- **Not started**: the file is still the template, or you have added almost nothing (fewer than 30 words).
- **Draft**: you wrote something, but there are leftovers. Template comments are still there, the intro at the top was not deleted, or the "Submitting the exercise" section is still at the bottom. It is also Draft if you wrote fewer than 150 words.
- **Ready**: the template parts are cleaned up and there is enough written.
- **Git quiz**: Ready when a `results.png` or `results.jpg` is in its folder. Check yourself that your score is 90% or more.

Module 4 also needs slides and a recording after the talk outline is approved. The tracker does not check for these.

## Privacy

Short version: the tracker reads your files locally and writes files locally. Details are in [PRIVACY.md](PRIVACY.md). Please be careful with screenshots: they show your repo name and your progress. Do not share anyone else's progress without asking them first.

## Troubleshooting

Start with `campus-tracker --doctor`. It checks Git, the GitHub CLI and your login, and tells you what to fix.

**The tracker never needs GitHub to work.** Everything except the pull request line comes from the files on your computer. If anything is wrong with GitHub, the page still builds, and the pull request box tells you why and what to do:

| What you see | What it means | What to do |
| --- | --- | --- |
| "The GitHub CLI (gh) is not installed" | `gh` is not on your computer. | Install it from [cli.github.com](https://cli.github.com/), then `gh auth login`. Or run with `--no-pr`. |
| "You are not logged in to the GitHub CLI" | `gh` is installed but not signed in. | Run `gh auth login` and follow the steps. Or use `--no-pr`. |
| "GitHub cannot find this repo with your current login" | You are logged in as an account that cannot see your training repo. | Run `gh auth status`. If you have several accounts, `gh auth switch` picks the right one. |
| "This repo has no GitHub remote yet" | The repo was never pushed to GitHub. | Push it, or use `--no-pr`. |
| "Could not reach GitHub. You may be offline." | No connection, or GitHub was slow. | Check your connection and run again. |

Other problems:

- **"No 'submissions' folder in ..."**: you are not in your training repo. Go into it, or pass its path.
- **"Git is not installed"**: install it from [git-scm.com](https://git-scm.com/downloads).
- **`campus-tracker` is not found after `go install`**: add `~/go/bin` (or the folder `go env GOPATH` shows, plus `/bin`) to your `PATH`, or use Option B.
- **Everything shows "Not started"**: the tracker compares against the first commit of the repo. If you made your repo in an unusual way, open an issue and describe how.
- **A file I finished shows "Draft"**: read the note next to it. It says exactly what is left.
- **The dashboard says a file is not a tracker summary**: it only accepts files made by `--export`.

## Known limits

- It reads your local copy of the repo. Changes you have not pushed are counted, so it can differ from what is on GitHub.
- The module list matches the 2026 training template. If the template changes, update the folder names in `Modules` in `internal/tracker/config.go`.
- Word counts are rough on purpose.
- It runs only locally. A hosted version would need access to everyone's private repos, so there is not one on purpose. The hosted pages (the guide and the dashboard) only contain static files.

## Roadmap

Ideas, not promises. Open an issue if you want to help with one.

- Show which files are pushed and which are not.
- Show reviewer comments from the pull request.
- An opt-in weekly summary for trainees who ask for it.
- Windows and macOS testing in CI.

## Project layout

```
cmd/campus-tracker/   the program's entry point
internal/tracker/     the code: one small file per job, with tests next to it (see ARCHITECTURE.md)
docs/                 the hosted guide and the cohort dashboard (GitHub Pages)
examples/             a sample summary file you can drop into the dashboard
go.mod                the Go module (no dependencies)
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for how the pieces fit together.

## Contributing

Ideas, bug reports and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first, and please follow the [Code of Conduct](CODE_OF_CONDUCT.md). To report a security problem, see [SECURITY.md](SECURITY.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

To run the tests:

```
go test ./...
```

## License

MIT. See [LICENSE](LICENSE).
