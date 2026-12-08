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
- It does not upload anything and has no server. The only network call made by the tracker is the GitHub CLI asking GitHub about your own pull request, and you can turn that off with `--no-pr`.
- It does not change anything in your training repo. It only reads.
- It does not read other people's repos. The dashboard only sees files that trainees hand over themselves.

## Try it in one minute (no training repo needed)

You do not have to be a trainee or a member of any organization. Demo mode builds a throwaway sample repo and runs the tracker on it, so you can see every status.

Make sure Python and Git are installed before running the following commands.

**Linux and macOS:**

```bash
git clone https://github.com/HamidKhan1001/campus-expert-tracker.git
cd campus-expert-tracker
python3 tracker.py --demo
```

**Windows (PowerShell):**

```powershell
git clone https://github.com/HamidKhan1001/campus-expert-tracker.git
cd campus-expert-tracker
py tracker.py --demo
```

It prints where it wrote the page (a file called `tracker.html` in a `.campus-tracker` folder in your home folder). Open it in your browser.

On Windows, you can open the generated page directly from PowerShell:

```powershell
Start-Process "$HOME\.campus-tracker\tracker.html"
```

You do not need the GitHub CLI, a GitHub login or a training repo to try demo mode.

The tracker also works on **any** git repo that has a `submissions/` folder with the six module folders, so you can make a test repo of your own.

## Setup, step by step

You need Python and Git. The GitHub CLI is optional.

### 1. Python 3.8 or newer (3.9+ is tested in CI)

**Linux and macOS:**

```bash
python3 --version
```

**Windows:**

```powershell
py --version
```

If `py` is unavailable, try:

```powershell
python --version
```

If Python is missing, install it from [python.org/downloads](https://www.python.org/downloads/).

On Windows, if the installer offers an option to add Python to PATH, enable it. Reopen your terminal after installation and check the Python version again.

The tracker uses only the standard library, so there are no additional Python runtime dependencies to install.

### 2. Git

```bash
git --version
```

Get it from [git-scm.com](https://git-scm.com/downloads) if needed.

On Windows, reopen PowerShell after installing Git if the command is not recognized immediately.

### 3. The GitHub CLI (optional)

Only used for the pull request line. Without it, everything else still works.

```bash
gh --version
gh auth login
gh auth status
```

Install it from [cli.github.com](https://cli.github.com/). `gh auth status` should show the same account you use for the training. If you have several accounts, `gh auth switch` picks the right one.

You can skip this step if you only want to try demo mode or track your local progress.

### 4. Get the tracker

Pick one way. Both give you the same tool.

**Option A: install it (gives you a `campus-tracker` command)**

```bash
pip install git+https://github.com/HamidKhan1001/campus-expert-tracker.git
campus-tracker --version
```

On Windows, you can also install it using the Python launcher in PowerShell:

```powershell
py -m pip install git+https://github.com/HamidKhan1001/campus-expert-tracker.git
campus-tracker --version
```

If pip successfully installs the tracker but `campus-tracker` is not recognized, see [Windows PATH troubleshooting](#campus-tracker-is-not-recognized-on-windows).

You do not need administrator privileges for a user-level installation.

**Option B: just clone it and run the script**

```bash
git clone https://github.com/HamidKhan1001/campus-expert-tracker.git
```

Clone it somewhere that is **not** inside your training repo.

With this option, run:

**Linux and macOS:**

```bash
python3 /path/to/campus-expert-tracker/tracker.py
```

**Windows (PowerShell):**

```powershell
py "C:\path\to\campus-expert-tracker\tracker.py"
```

Replace the example path with the actual location of your cloned tracker repo.

Use the corresponding command wherever the examples below say `campus-tracker`.

## Using it

Go into your training repo and run:

```bash
cd path/to/trainee-26-yourname
campus-tracker
```

Or pass the path:

**Linux and macOS:**

```bash
campus-tracker ~/trainee-26-yourname
```

**Windows (PowerShell):**

```powershell
campus-tracker "$HOME\trainee-26-yourname"
```

Adjust the path to match the location of your training repo. Keep paths in quotation marks if they contain spaces.

The page is written to `~/.campus-tracker/tracker.html` by default, outside your training repo on purpose, so it does not accidentally end up in your pull request.

On Windows, you can open the page using:

```powershell
Start-Process "$HOME\.campus-tracker\tracker.html"
```

Change the output location with `CAMPUS_TRACKER_HOME` or `-o`. Run it again for a fresh view, because the page is a snapshot.

| Option | What it does |
| --- | --- |
| `repo` | Path to your training repo. Default: the current folder. |
| `-o FILE`, `--out FILE` | Where to write the HTML page. |
| `--export FILE` | Also write a statuses-only JSON summary you may share. |
| `--no-pr` | Do not ask GitHub about your pull request. |
| `--no-history` | Do not keep the daily progress history. |
| `--demo` | Run on a made-up sample repo. |
| `--doctor` | Check Python, Git and your GitHub login, and say how to fix what is missing. |
| `--version` | Print the version. |

The daily history is kept in a small file called `tracker-history-<repo>.json` next to the HTML page, in `~/.campus-tracker`. Delete it any time.

## Sharing your progress (optional)

If a program manager, mentor or study group asks to see where you are, you can give them a summary file instead of access to your repo:

```bash
campus-tracker --export my-progress.json
```

The file contains your repo name, a status per exercise, word counts and the state of your pull request. **It never contains your answers.** Open it in a text editor before you send it, so you know exactly what you are sharing. Sharing is always your choice.

## The cohort dashboard

For whoever collects the summary files, there is a dashboard page that runs entirely in the browser:

1. Open the [dashboard](https://hamidkhan1001.github.io/campus-expert-tracker/admin.html) (or `docs/admin.html` from a clone).
2. Drop in the `.json` files, or click **Load sample data** to look around first.
3. See the cohort at a glance: number of trainees, average progress, how many have finished, how many have not started, and how many have a pull request open.
4. See completion by module, and a table of trainees you can search, filter, sort and download as CSV.

On Windows, you can open the local dashboard from inside the cloned tracker repo:

```powershell
Start-Process ".\docs\admin.html"
```

To generate a sample summary file without using a training repo:

```bash
campus-tracker --demo --export test-progress.json
```

If you are running directly from a clone on Windows:

```powershell
py tracker.py --demo --export test-progress.json
```

Load the generated `test-progress.json` file into the cohort dashboard.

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

Start with:

```bash
campus-tracker --doctor
```

If you are running directly from a clone:

**Linux and macOS:**

```bash
python3 tracker.py --doctor
```

**Windows:**

```powershell
py tracker.py --doctor
```

It checks Python, Git, the GitHub CLI, your login and the training repo, and tells you what to fix.

If you are only trying demo mode, the following diagnostic messages may be expected:

- The GitHub CLI is not installed. It is optional and is only needed for the pull request line.
- No `submissions/` folder was found. This is expected when running the diagnostic command outside a training repo.

These messages do not prevent demo mode from working.

### `campus-tracker` is not recognized on Windows

If pip successfully installs the tracker but PowerShell reports a `CommandNotFoundException` when you run `campus-tracker`, the Python Scripts directory may not be included in PATH.

This can happen when pip defaults to a user-level installation because the system site-packages directory is not writable.

For a user-level installation made with `py -m pip`, run the following commands in PowerShell:

```powershell
$scripts = py -c "import sysconfig; print(sysconfig.get_path('scripts', scheme='nt_user'))"
Write-Output $scripts
$env:Path = "$scripts;$env:Path"
campus-tracker --version
```

This detects the Python user Scripts directory without hardcoding the Python version and adds it to PATH for the current PowerShell session.

If you installed the tracker using a different Python interpreter, use that interpreter instead of `py` to locate the corresponding Scripts directory. You can also use the directory printed in pip's installation warning.

If the command now prints the installed tracker version, the tracker is ready to use.

The PATH change above only applies to the current terminal session.

To make the change permanent:

1. Search for **Edit environment variables for your account** in the Windows Start menu.
2. Under **User variables**, select `Path` and click **Edit**.
3. Click **New** and paste the Scripts directory printed by the command above.
4. Save the changes and reopen PowerShell or your VS Code terminal.
5. Run `campus-tracker --version` again.

Do not remove or replace existing PATH entries.

You can also avoid the PATH requirement by cloning the repo and running the script directly:

```powershell
py tracker.py --demo
```

Run this command from inside the cloned tracker repo.

### GitHub and pull request problems

**The tracker never needs GitHub to work.** Everything except the pull request line comes from the files on your computer. If anything is wrong with GitHub, the page still builds, and the pull request box tells you why and what to do:

| What you see | What it means | What to do |
| --- | --- | --- |
| "The GitHub CLI (gh) is not installed" | `gh` is not on your computer. | Install it from [cli.github.com](https://cli.github.com/), then `gh auth login`. Or run with `--no-pr`. |
| "You are not logged in to the GitHub CLI" | `gh` is installed but not signed in. | Run `gh auth login` and follow the steps. Or use `--no-pr`. |
| "GitHub cannot find this repo with your current login" | You are logged in as an account that cannot see your training repo. | Run `gh auth status`. If you have several accounts, `gh auth switch` picks the right one. |
| "This repo has no GitHub remote yet" | The repo was never pushed to GitHub. | Push it, or use `--no-pr`. |
| "Could not reach GitHub. You may be offline." | No connection, or GitHub was slow. | Check your connection and run again. |

### Other problems

- **"No 'submissions' folder in ..."**: you are not in your training repo. Go into it, or pass its path. If you only want to try the tracker, run with `--demo`.
- **"Git is not installed"**: install it from [git-scm.com](https://git-scm.com/downloads).
- **`python3` is not found on Windows**: use `py`, or `python` if the Python launcher is unavailable.
- **`pip` is not recognized on Windows**: try `py -m pip --version` and use `py -m pip` instead of `pip`.
- **Everything shows "Not started"**: the tracker compares against the first commit of the repo. If you made your repo in an unusual way, open an issue and describe how.
- **A file I finished shows "Draft"**: read the note next to it. It says exactly what is left.
- **The dashboard says a file is not a tracker summary**: it only accepts files made by `--export`.

## Known limits

- It reads your local copy of the repo. Changes you have not pushed are counted, so it can differ from what is on GitHub.
- The module list matches the 2026 training template. If the template changes, update the folder names in `MODULES` at the top of `tracker.py`.
- Word counts are rough on purpose.
- It runs only locally. A hosted version would need access to everyone's private repos, so there is not one on purpose. The hosted pages (the guide and the dashboard) only contain static files.

## Roadmap

Ideas, not promises. Open an issue if you want to help with one.

- Show which files are pushed and which are not.
- Show reviewer comments from the pull request.
- An opt-in weekly summary for trainees who ask for it.
- Windows and macOS testing in CI.

## Project layout

```text
src/campus_tracker/   the package: one small module per job (see ARCHITECTURE.md)
tests/                unit tests
docs/                 the hosted guide and the cohort dashboard (GitHub Pages)
examples/             a sample summary file you can drop into the dashboard
tracker.py            lets you run the tool from a clone without installing it
pyproject.toml        packaging, so pip install works
```

See [ARCHITECTURE.md](ARCHITECTURE.md) for how the pieces fit together.

## Contributing

Ideas, bug reports and pull requests are welcome. Read [CONTRIBUTING.md](CONTRIBUTING.md) first, and please follow the [Code of Conduct](CODE_OF_CONDUCT.md). To report a security problem, see [SECURITY.md](SECURITY.md). Changes are listed in [CHANGELOG.md](CHANGELOG.md).

Run the tests from the root of the cloned tracker repo.

**Linux and macOS:**

```bash
python3 -m unittest discover -s tests
```

**Windows (PowerShell):**

```powershell
py -m unittest discover -s tests
```

For more detailed test output, add `-v` to the command:

```powershell
py -m unittest discover -s tests -v
```

## License

MIT. See [LICENSE](LICENSE).