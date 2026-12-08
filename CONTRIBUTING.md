# Contributing

Thanks for wanting to help. This is a small project, so the process is simple.

## Ground rules

- Be kind. See the [Code of Conduct](CODE_OF_CONDUCT.md).
- **Privacy comes first.** The tool must keep working locally and must never read, send or store anyone's answers. A change that breaks this will not be merged.
- Keep it simple. The tracker uses only the Python standard library, and the dashboard is a single static page with no external requests.

## Ways to help

- Report a bug or a confusing part of the README.
- Test it on Windows, macOS or Linux and tell us what happened.
- Pick something from the roadmap in the README.
- Improve the wording of the docs.

## Where things are

The code is in `src/campus_tracker/`, one small module per job. Read [ARCHITECTURE.md](ARCHITECTURE.md) first, it is short.

## Setting up

```
git clone https://github.com/HamidKhan1001/campus-expert-tracker.git
cd campus-expert-tracker
pip install -e .
python3 -m unittest discover -s tests
campus-tracker --demo
```

`--demo` builds a sample repo, so you do not need a training repo to work on this.

## Making a change

1. Open an issue first for anything bigger than a small fix, so we can agree on it.
2. Fork the repo and make a branch.
3. Make your change and add or update a test in `tests/` when you change behavior.
4. Run the tests and try `python3 tracker.py --demo`. If you changed the dashboard, open `docs/admin.html` and click **Load sample data**.
5. Open a pull request and describe what you changed and why.

## If the training template changes

The six module folders are listed in `MODULES` in `src/campus_tracker/config.py`, and the dashboard has the same list in `MODS` in `docs/admin.html`. Update both, and add a note to the changelog.

## If you change the summary file format

Change the `schema` value (for example to `v2`), keep the dashboard able to read the old one if you can, and document it in the README.

## Style

Plain, readable code with short comments where the reason is not obvious. Plain, friendly writing in the docs.
