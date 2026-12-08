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

## What you need

- Python 3.9 or newer (nothing else to install)
- Git
- The [GitHub CLI](https://cli.github.com/), logged in as your own account (`gh auth login`). This is only needed for the pull request line. Without it, everything else still works.

## How to run it

1. Clone this repo somewhere that is **not** inside your training repo.
2. Go to your training repo and run:

   ```
   python3 /path/to/campus-tracker/tracker.py
   ```

   Or pass the path to your training repo:

   ```
   python3 /path/to/campus-tracker/tracker.py ~/trainee-26-yourname
   ```

3. Open `tracker.html` (it is written next to the script). Use `-o` to choose another file name:

   ```
   python3 tracker.py -o progress.html
   ```

Run it again whenever you want a fresh view. The page is a snapshot and does not update itself.

## How it decides each status

For each exercise file it compares your version with the original template from the first commit of your repo.

- **Not started**: the file is still the template, or you have added almost nothing.
- **Draft**: you wrote something, but there are leftovers. Template comments are still there, the intro at the top was not deleted, or the "Submitting the exercise" section is still at the bottom. Also Draft if you wrote fewer than 150 words.
- **Ready**: the template parts are cleaned up and there is enough written.
- **Git quiz** is Ready when a `results.png` or `results.jpg` is in its folder. Check that your score is 90% or more yourself.

Module 4 also needs your slides and recording after the talk outline is approved. The tracker does not check for these.

## Sharing it

Opening the page on your own computer is private. If you share a screenshot, it shows your repo name and your own progress, so check what is visible before you post it. Please do not share anyone else's progress without asking them first.

## Known limits

- It reads your local copy of the repo. Changes you have not pushed are counted, so it can differ from what is on GitHub.
- The module list matches the 2026 training template. If the template changes, the folder names in `MODULES` at the top of `tracker.py` need updating.
- The word counts are rough on purpose.

## Contributing

Ideas and fixes are welcome. Open an issue or a pull request. Some ideas for later:

- show which files are pushed and which are not
- show reviewer comments from the pull request
- a weekly summary people can opt in to

## License

MIT, see [LICENSE](LICENSE).
