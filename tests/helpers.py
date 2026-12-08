"""Shared bits for the tests."""
import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent / "src"))

from campus_tracker.demo import make_demo_repo  # noqa: E402


def demo_repo() -> Path:
    """A fresh sample repo in a temp folder."""
    path = Path(tempfile.mkdtemp()) / "trainee-26-demo"
    make_demo_repo(path)
    return path
