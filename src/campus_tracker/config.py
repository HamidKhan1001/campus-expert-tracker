"""The things most likely to change when the training changes."""
from __future__ import annotations

from typing import NamedTuple

SCHEMA = "campus-expert-tracker/v1"   # version of the shareable summary file
MIN_WORDS = 150                       # below this, a finished-looking file is probably too thin
STARTED_WORDS = 30                    # below this, the file still counts as not started


class Module(NamedTuple):
    folder: str
    title: str
    description: str


# Matches the 2026 training template. If the template changes, edit this list
# (and MODS in docs/admin.html, which has the same list).
MODULES = (
    Module("01-introduction", "Introduction", "Community assessment"),
    Module("02-inclusive-communities", "Inclusive Communities", "Inclusion analysis"),
    Module("03-information-design", "Information Design", "Workshop design"),
    Module("04-public-speaking", "Public Speaking", "Talk proposal (slides and recording come after approval)"),
    Module("05-git-quiz", "Git Quiz", "Quiz, 90% or more, screenshot named results"),
    Module("06-community-impact", "Community Impact", "Impact proposal"),
)

QUIZ_FOLDER = "05-git-quiz"
