"""The command line: parse options, run the checks, write the outputs."""
from __future__ import annotations

import argparse
import json
import os
import shutil
import sys
import tempfile
from pathlib import Path

from . import __version__
from .checks import check_module
from .config import MODULES
from .demo import make_demo_repo
from .doctor import doctor
from .github import git_summary, pr_info, repo_identity, submission_files
from .history import update_history
from .render import render
from .report import build_export, summarize


def default_out_dir() -> Path:
    """Where pages are written unless you say otherwise. Never inside your training repo."""
    return Path(os.environ.get("CAMPUS_TRACKER_HOME") or Path.home() / ".campus-tracker")


def build_parser() -> argparse.ArgumentParser:
    ap = argparse.ArgumentParser(prog="campus-tracker",
                                 description="Local progress tracker for the Campus Expert training.")
    ap.add_argument("repo", nargs="?", default=".", help="path to your training repo (default: current folder)")
    ap.add_argument("-o", "--out", default=None,
                    help="output HTML file (default: tracker.html in ~/.campus-tracker)")
    ap.add_argument("--export", metavar="FILE", help="also write a statuses-only JSON summary you can choose to share")
    ap.add_argument("--no-pr", action="store_true", help="do not ask GitHub about your pull request")
    ap.add_argument("--no-history", action="store_true", help="do not keep a daily progress history")
    ap.add_argument("--demo", action="store_true", help="run on a made-up sample repo (no training repo needed)")
    ap.add_argument("--doctor", action="store_true", help="check git, Python and your GitHub login, then exit")
    ap.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return ap


def main(argv=None) -> None:
    args = build_parser().parse_args(argv)

    out = Path(args.out).expanduser().resolve() if args.out else default_out_dir() / "tracker.html"
    use_gh, keep_history = not args.no_pr, not args.no_history
    if args.demo:
        repo = Path(tempfile.mkdtemp(prefix="campus-tracker-demo-")) / "trainee-26-demo"
        make_demo_repo(repo)
        use_gh, keep_history = False, False
    else:
        repo = Path(args.repo).expanduser().resolve()

    if args.doctor:
        doctor(repo)
        return
    if shutil.which("git") is None:
        sys.exit("Git is not installed or not on your PATH. Install it from https://git-scm.com/downloads, "
                 "then try again. (`campus-tracker --doctor` checks everything.)")
    if not (repo / "submissions").exists():
        sys.exit(f"No 'submissions' folder in {repo}. Run this inside your training repo, or pass its path.")

    results = [check_module(repo, m.folder) for m in MODULES]
    for module, result in zip(MODULES, results):
        result["files"] = submission_files(repo, module.folder)
    pr, ident = pr_info(repo, use_gh), repo_identity(repo, use_gh)
    out.parent.mkdir(parents=True, exist_ok=True)
    hist = update_history(out.parent, ident[1], summarize(results)) if keep_history else []
    out.write_text(render(results, pr, git_summary(repo), ident, hist), encoding="utf-8")

    print(f"Wrote {out}")
    for m, r in zip(MODULES, results):
        print(f"  {r['status']:<12} {m.title}: {r['note']}")
        for file in r["files"]:
            state = {True: "pushed", False: "not pushed", None: "push status unavailable"}[file["pushed"]]
            print(f"    {file['name']}: {state}")
    if not pr["known"] and use_gh:
        print(f"Note: {pr['text']} {pr.get('hint', '')}".rstrip())
    if args.export:
        Path(args.export).expanduser().write_text(
            json.dumps(build_export(results, pr, ident), indent=2), encoding="utf-8")
        print(f"Wrote {args.export} (statuses only, safe to share if you choose to)")


if __name__ == "__main__":
    main()
