"""`--doctor`: check what the tracker depends on and say how to fix what is missing."""
from __future__ import annotations

import re
import shutil
import subprocess
import sys
from pathlib import Path

from . import __version__


def doctor(repo: Path) -> None:
    def ok(good: bool, msg: str) -> None:
        print(("  [ok]   " if good else "  [fix]  ") + msg)

    print(f"Campus Expert tracker {__version__} checks")
    ok(sys.version_info >= (3, 8), f"Python {sys.version.split()[0]} (3.8 or newer needed)")
    has_git = shutil.which("git") is not None
    ok(has_git, "Git is installed" if has_git else "Git is missing. Install it from https://git-scm.com/downloads")
    if shutil.which("gh") is None:
        ok(False, "GitHub CLI is not installed. It is optional, only for the pull request line. "
                  "Install from https://cli.github.com/, or run with --no-pr")
    else:
        r = subprocess.run(["gh", "auth", "status"], capture_output=True, text=True, timeout=30)
        who = re.search(r"account (\S+)", (r.stdout or "") + (r.stderr or ""))
        if r.returncode == 0:
            ok(True, f"GitHub CLI is logged in{' as ' + who.group(1) if who else ''}")
        else:
            ok(False, "GitHub CLI is installed but not logged in. Run `gh auth login`, or use --no-pr")
    found = (repo / "submissions").exists()
    ok(found, f"Found a submissions folder in {repo}" if found else
       f"No 'submissions' folder in {repo}. Run this inside your training repo, or pass its path")
