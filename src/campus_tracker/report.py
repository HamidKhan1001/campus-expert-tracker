"""Turn results into counts and into the shareable summary file."""
from __future__ import annotations

from datetime import datetime, timezone

from . import __version__
from .config import MODULES, SCHEMA


def summarize(results) -> dict:
    ready = sum(1 for r in results if r["status"] == "Ready")
    draft = sum(1 for r in results if r["status"] == "Draft")
    total = len(results)
    return {"ready": ready, "draft": draft, "not_started": total - ready - draft,
            "percent": round(100 * ready / total)}


def build_export(results, pr, ident) -> dict:
    """A small summary that is safe to share: statuses and counts only, never your answers."""
    return {
        "schema": SCHEMA,
        "tool_version": __version__,
        "generated": datetime.now(timezone.utc).isoformat(timespec="seconds"),
        "trainee": {"repo": ident[1], "owner": ident[0]},
        "summary": summarize(results),
        "modules": [
            {"id": m.folder, "title": m.title, "status": r["status"], "words": r.get("words")}
            for m, r in zip(MODULES, results)
        ],
        "pull_request": {"state": pr.get("state", "unknown"), "text": pr["text"]},
    }
