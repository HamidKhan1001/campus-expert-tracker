"""A throwaway sample repo, so anyone can try the tracker without a training repo."""
from __future__ import annotations

import subprocess
from pathlib import Path

from .config import MODULES, QUIZ_FOLDER

DEMO_TEMPLATE = (
    "## Introduction to this exercise\nSome intro text from the template.\n\n"
    "# Module: Exercise\n## Section one\n<!-- template question -->\n\n"
    "## Section two\n<!-- another question -->\n\n"
    "<!-- be sure to delete this last section before submitting -->\n"
    "# Submitting the exercise\n- Commit the changes.\n"
)


def make_demo_repo(path: Path) -> None:
    """Build a repo where one exercise is ready, one is a draft and the rest are untouched."""
    def git(*args):
        subprocess.run(["git", "-c", "user.name=Demo", "-c", "user.email=demo@example.com", *args],
                       cwd=path, check=True, capture_output=True)
    path.mkdir(parents=True, exist_ok=True)
    git("init", "-q", "-b", "main")
    for m in MODULES:
        d = path / "submissions" / m.folder
        d.mkdir(parents=True, exist_ok=True)
        if m.folder != QUIZ_FOLDER:
            (d / "exercise.md").write_text(DEMO_TEMPLATE, encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "Initial template")
    words = " ".join(["sample"] * 200)
    (path / "submissions/01-introduction/exercise.md").write_text(
        f"# Module: Exercise\n## Section one\n{words}\n\n## Section two\n{words}\n", encoding="utf-8")
    (path / "submissions/02-inclusive-communities/exercise.md").write_text(
        DEMO_TEMPLATE.replace("<!-- template question -->", " ".join(["draft"] * 60)), encoding="utf-8")
    git("add", "-A")
    git("commit", "-q", "-m", "Work in progress")
