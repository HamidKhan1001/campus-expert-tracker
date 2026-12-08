"""A tiny daily history, so the page can show progress over time."""
from __future__ import annotations

import json
from datetime import date
from pathlib import Path


def history_path(out_dir: Path, name: str) -> Path:
    return out_dir / f"tracker-history-{name}.json"


def update_history(out_dir: Path, name: str, summary: dict) -> list:
    """Keep one snapshot per day, the last 60 days."""
    p = history_path(out_dir, name)
    try:
        hist = json.loads(p.read_text(encoding="utf-8")) if p.exists() else []
    except ValueError:
        hist = []
    today = date.today().isoformat()
    snap = {"date": today, **{k: summary[k] for k in ("ready", "draft", "not_started", "percent")}}
    hist = [h for h in hist if h.get("date") != today] + [snap]
    p.write_text(json.dumps(hist[-60:], indent=1), encoding="utf-8")
    return hist
