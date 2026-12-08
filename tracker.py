#!/usr/bin/env python3
"""Run the tracker straight from a clone, no install needed: `python3 tracker.py`.

The real code lives in src/campus_tracker/. This file only makes the old command keep working.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from campus_tracker.cli import main  # noqa: E402

if __name__ == "__main__":
    main()
