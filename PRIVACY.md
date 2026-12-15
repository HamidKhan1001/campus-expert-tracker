# Privacy

This tool is built so that your training work stays with you.

## What it reads

- The files inside the `submissions/` folder of the repo you point it at (including the original template from the first commit).
- Your git status and remote address, to show the repo name and branch.
- With the GitHub CLI logged in, your own pull request from `submissions` to `main`, and whether the repo is private or public.

## What it writes

- `tracker.html`: the progress page, in `~/.campus-tracker` on your computer (outside your training repo).
- `tracker-history-<repo>.json`: one small entry per day (counts only), next to the page. Use `--no-history` to skip it, or delete the file.
- With `--export`: a summary file. It contains the repo name, a status per exercise, word counts, the pull request state and the date. **It never contains the text of your answers.**

Filenames and push-status markers appear on your local page and in the terminal only. They are never included in the exported summary.

## What leaves your computer

Nothing is sent by the tracker. The only network traffic is the GitHub CLI asking GitHub about your own pull request. Use `--no-pr` to avoid even that.

There are no analytics, no accounts, no cookies and no server.

## The hosted pages

The guide and the cohort dashboard are static pages hosted on GitHub Pages. The dashboard reads the files you give it inside your browser tab and keeps them in memory only. Nothing is uploaded or stored, and closing the tab clears it. GitHub Pages itself may log normal web requests, as any website does.

## Sharing

Sharing a summary file or a screenshot is your choice. Check what it shows first. Please do not share another person's progress without asking them.

## Questions

Open an issue at https://github.com/HamidKhan1001/campus-expert-tracker/issues. Do not paste private training content into an issue.
