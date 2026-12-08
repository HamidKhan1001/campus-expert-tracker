# Campus Expert training tracker

A small script that shows how far along you are in the GitHub Campus Expert training. It looks at your own training repo and makes one page you can open in your browser: which of the six exercises are not started, in draft or ready, what is left, and what your pull request is doing.

It is an unofficial, community-made tool. It is optional, and nobody has to use it.

## What it does

- Reads the files in the `submissions/` folder of your own training repo, on your own machine.
- Marks each exercise as **Not started**, **Draft** or **Ready**.
- Asks GitHub (through the GitHub CLI) about your pull request from `submissions` to `main`.
- Writes a single `tracker.html` with your progress and a list of what is left.

## What it does not do

- It does not judge your answers. It only checks structure and length, so "Ready" means the file looks finished, not that it is good.
- It does not replace your reviewer. Only the program manager decides what is approved.
- It does not upload anything. There is no server and nobody else can see your progress. The only network call is the GitHub CLI asking GitHub about your own pull request.
- It does not write or change anything in your training repo. It only reads.

## Setup, step by step

You need three things. Check each one in a terminal (on Windows, use PowerShell).

### 1. Python 3.9 or newer

```
python3 --version
```

On Windows, try `py --version` instead. If you do not have it, install it from [python.org/downloads](https://www.python.org/downloads/). There is nothing else to install: the script uses only the standard library.

### 2. Git

```
git --version
```

If it is missing, get it from [git-scm.com](https://git-scm.com/downloads). You already need Git for the training.

### 3. The GitHub CLI (optional)

This is only used for the pull request line. Without it, everything else still works.

```
gh --version
```

Install it from [cli.github.com](https://cli.github.com/), then log in with the same account you use for the training:

```
gh auth login
gh auth status
```

`gh auth status` should show your own username as the active account. If you have several accounts, run `gh auth switch` to pick the right one.

### 4. Get the tracker

Clone this repo somewhere that is **not** inside your training repo:

```
git clone https://github.com/HamidKhan1001/campus-expert-tracker.git
```

### 5. Run it

Go into your training repo and run the script from there:

```
cd path/to/trainee-26-yourname
python3 /path/to/campus-expert-tracker/tracker.py
```

Or stay where you are and pass the path to your training repo:

```
python3 tracker.py ~/trainee-26-yourname
```

On Windows, use `py` instead of `python3`.

The page is written to `tracker.html` next to the script. Open it in your browser. Use `-o` to pick another file name:

```
python3 tracker.py -o progress.html
```

Run it again whenever you want a fresh view. The page is a snapshot and does not update itself.

## Troubleshooting

- **"No 'submissions' folder in ..."**: you are not in your training repo. Go into it, or pass its path.
- **The pull request line says it could not reach GitHub**: run `gh auth status`. The active account must be the one that can see your training repo.
- **`python3` is not found on Windows**: use `py` instead.
- **Everything shows "Not started"**: the tool compares your files with the first commit of the repo. If you created your repo in an unusual way, open an issue and describe how.

## How it decides each status

For each exercise file it compares your version with the original template from the first commit of your repo.

- **Not started**: the file is still the template, or you have added almost nothing.
- **Draft**: you wrote something, but there are leftovers. Template comments are still there, the intro at the top was not deleted, or the "Submitting the exercise" section is still at the bottom. It is also Draft if you wrote fewer than 150 words.
- **Ready**: the template parts are cleaned up and there is enough written.
- **Git quiz** is Ready when a `results.png` or `results.jpg` is in its folder. Check yourself that your score is 90% or more.

Module 4 also needs your slides and recording after the talk outline is approved. The tracker does not check for these.

## Sharing it

Opening the page on your own computer is private. If you share a screenshot, it shows your repo name and your own progress, so check what is visible before you post it. Please do not share anyone else's progress without asking them first.

## Known limits

- It reads your local copy of the repo. Changes you have not pushed are counted, so it can differ from what is on GitHub.
- The module list matches the 2026 training template. If the template changes, update the folder names in `MODULES` at the top of `tracker.py`.
- The word counts are rough on purpose.
- It only runs locally. A hosted version would need access to everyone's private training repos, so there is not one on purpose. The [guide page](https://hamidkhan1001.github.io/campus-expert-tracker/) is the only thing that is hosted, and it just repeats these instructions.

## Contributing

Ideas and fixes are welcome. Open an issue or a pull request. Some ideas for later:

- show which files are pushed and which are not
- show reviewer comments from the pull request
- a weekly summary people can opt in to

## License

MIT, see [LICENSE](LICENSE).
