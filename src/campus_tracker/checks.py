"""Decide the status of each exercise from the files in the repo. Read-only."""
from __future__ import annotations

import re
import subprocess
from pathlib import Path

from .config import MIN_WORDS, QUIZ_FOLDER, STARTED_WORDS


def written_words(text: str) -> int:
    """Count the words you wrote: template comments, intro and submit sections are removed."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"^##? Introduction to this exercise.*?(?=^# )", "", text, flags=re.S | re.M)
    text = re.sub(r"^# Submitting the exercise.*\Z", "", text, flags=re.S | re.M)
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    return len(re.findall(r"\w+", " ".join(lines)))


def leftovers(text: str) -> list[str]:
    """Parts of the template that should be deleted before submitting."""
    left = []
    n = text.count("<!--")
    if n:
        left.append(f"{n} template comment(s) still in the file")
    if re.search(r"Introduction to this exercise", text):
        left.append("intro section at the top not deleted")
    if re.search(r"# Submitting the exercise", text):
        left.append("'Submitting the exercise' section not deleted")
    return left


def original_text(repo: Path, path: Path) -> str:
    """The file as it was in the repo's first commit (the untouched template)."""
    try:
        root = subprocess.run(["git", "rev-list", "--max-parents=0", "HEAD"], cwd=repo,
                              capture_output=True, text=True, timeout=10).stdout.split()[0]
        rel = path.relative_to(repo).as_posix()
        return subprocess.run(["git", "show", f"{root}:{rel}"], cwd=repo,
                              capture_output=True, text=True, timeout=10).stdout
    except (OSError, IndexError, subprocess.TimeoutExpired):
        return ""


def check_module(repo: Path, folder: str) -> dict:
    """Return {"status": Ready | Draft | Not started, "note": why, "words": n}."""
    d = repo / "submissions" / folder
    files = sorted(d.glob("*.md")) if d.exists() else []
    if folder == QUIZ_FOLDER:
        shot = [p for p in d.glob("results.*") if p.suffix.lower() in {".png", ".jpg", ".jpeg"}]
        if shot:
            return {"status": "Ready", "note": f"{shot[0].name} found. Check the score is 90% or more."}
        return {"status": "Not started", "note": "No results.png/.jpg in the folder yet."}
    if not files:
        return {"status": "Not started", "note": "File not found."}
    text = files[0].read_text(encoding="utf-8")
    orig = original_text(repo, files[0])
    words, left = max(0, written_words(text) - written_words(orig)), leftovers(text)
    if text.strip() == orig.strip() or words < STARTED_WORDS:
        return {"status": "Not started", "note": "Still the empty template.", "words": words}
    if left:
        return {"status": "Draft", "note": "; ".join(left), "words": words}
    if words < MIN_WORDS:
        return {"status": "Draft", "note": f"Only {words} words, probably too thin.", "words": words}
    return {"status": "Ready", "note": f"{words} words written, template cleaned up.", "words": words}
