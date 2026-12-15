"""Everything that talks to git or the GitHub CLI. Every failure becomes a readable message."""
from __future__ import annotations

import json
import re
import shutil
import subprocess
from pathlib import Path


def classify_gh_failure(stderr: str) -> tuple[str, str]:
    """Turn a gh error into a plain explanation and a next step."""
    low = stderr.lower()
    if any(k in low for k in ("not logged in", "gh auth login", "authentication", "bad credentials", "http 401")):
        return ("You are not logged in to the GitHub CLI, so the pull request line is skipped.",
                "Run `gh auth login`, or use --no-pr to hide this line.")
    if any(k in low for k in ("could not resolve to a repository", "http 404", "not found")):
        return ("GitHub cannot find this repo with your current login.",
                "Run `gh auth status`. If you have several accounts, use `gh auth switch` to pick the one that can see your training repo.")
    if any(k in low for k in ("no git remotes", "none of the git remotes", "no remote")):
        return ("This repo has no GitHub remote yet, so there is no pull request to look up.",
                "Push your repo to GitHub first, or use --no-pr.")
    if any(k in low for k in ("could not resolve host", "dial tcp", "timeout", "timed out", "network", "connection")):
        return ("Could not reach GitHub. You may be offline.",
                "Check your connection and run it again, or use --no-pr.")
    detail = " ".join(stderr.split())[:120]
    return (f"The GitHub CLI reported a problem{': ' + detail if detail else ''}.",
            "Run `gh auth status` to check your login, or use --no-pr.")


def _unknown(text: str, hint: str) -> dict:
    return {"known": False, "state": "unknown", "text": text, "hint": hint}


def pr_info(repo: Path, use_gh: bool = True) -> dict:
    """Pull request state. Never raises."""
    if not use_gh:
        return _unknown("Pull request lookup is off (demo or --no-pr).", "")
    if shutil.which("gh") is None:
        return _unknown("The GitHub CLI (gh) is not installed, so the pull request line is skipped.",
                        "Install it from https://cli.github.com/ and run `gh auth login`, or use --no-pr to hide this line.")
    try:
        out = subprocess.run(
            ["gh", "pr", "list", "--head", "submissions", "--state", "all",
             "--json", "number,state,url,reviewDecision,isDraft"],
            cwd=repo, capture_output=True, text=True, timeout=30,
        )
    except subprocess.TimeoutExpired:
        return _unknown("GitHub took too long to answer.", "Try again in a moment, or use --no-pr.")
    except OSError as e:
        return _unknown(f"Could not run the GitHub CLI ({e.__class__.__name__}).", "Use --no-pr to hide this line.")
    if out.returncode != 0:
        text, hint = classify_gh_failure(out.stderr or out.stdout or "")
        return _unknown(text, hint)
    try:
        prs = json.loads(out.stdout or "[]")
    except ValueError:
        return _unknown("GitHub gave an answer the tracker could not read.", "Use --no-pr to hide this line.")
    if not prs:
        return {"known": True, "text": "No pull request opened yet.", "state": "none", "hint": ""}
    pr = prs[0]
    text = f"PR #{pr['number']} is {pr['state'].lower()}"
    if pr.get("reviewDecision"):
        text += f", review: {pr['reviewDecision'].lower().replace('_', ' ')}"
    return {"known": True, "text": text, "state": pr["state"], "url": pr["url"], "hint": ""}


def repo_identity(repo: Path, use_gh: bool = True) -> tuple[str, str, str]:
    """(owner, name, visibility) from the git remote and gh; falls back to the folder name."""
    owner, name = "", repo.name
    try:
        url = subprocess.run(["git", "remote", "get-url", "origin"], cwd=repo, capture_output=True,
                             text=True, timeout=10).stdout.strip()
        m = re.search(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?$", url)
        if m:
            owner, name = m.group(1), m.group(2)
    except (OSError, subprocess.TimeoutExpired):
        pass
    vis = ""
    if not use_gh or shutil.which("gh") is None:
        return owner, name, vis
    try:
        out = subprocess.run(["gh", "repo", "view", "--json", "isPrivate"], cwd=repo, capture_output=True,
                             text=True, timeout=20)
        if out.returncode == 0:
            vis = "Private" if json.loads(out.stdout).get("isPrivate") else "Public"
    except (OSError, subprocess.TimeoutExpired, ValueError):
        pass
    return owner, name, vis


def git_summary(repo: Path) -> str:
    """The branch line from `git status -sb` and a count of uncommitted files."""
    try:
        r = subprocess.run(["git", "status", "-sb"], cwd=repo, capture_output=True, text=True, timeout=10)
        first = r.stdout.splitlines()[0] if r.stdout else ""
        dirty = len(r.stdout.splitlines()) - 1
        return f"{first}  ({dirty} uncommitted file(s))"
    except OSError:
        return ""


def submission_files(repo: Path, folder: str) -> list[dict]:
    """Compare local files with the cached origin/submissions ref, without fetching."""
    directory = repo / "submissions" / folder
    results = []
    try:
        ref = subprocess.run(
            ["git", "rev-parse", "--verify", "refs/remotes/origin/submissions^{commit}"],
            cwd=repo, capture_output=True, text=True, timeout=10,
        )
        if ref.returncode:
            return results
        listed = subprocess.run(
            ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z", "--",
             directory.relative_to(repo).as_posix()],
            cwd=repo, capture_output=True, text=True, timeout=10,
        )
        if listed.returncode:
            return results
        files = sorted({repo / name for name in listed.stdout.split("\0") if name})
        files = [path for path in files if path.is_file()
                 and not any(part.startswith(".") for part in path.relative_to(directory).parts)]
        results = [{"name": path.relative_to(directory).as_posix(), "pushed": None} for path in files]
        # Pin the comparison to one commit even if another process fetches while we run.
        for path, result in zip(files, results):
            rel = path.relative_to(repo).as_posix()
            tracked = subprocess.run(
                ["git", "ls-files", "--error-unmatch", "--", rel],
                cwd=repo, capture_output=True, timeout=10,
            )
            diff = subprocess.run(
                ["git", "diff", "--no-ext-diff", "--quiet", ref.stdout.strip(), "--", rel],
                cwd=repo, capture_output=True, timeout=10,
            )
            if diff.returncode in (0, 1) and tracked.returncode in (0, 1):
                result["pushed"] = tracked.returncode == 0 and diff.returncode == 0
    except (OSError, subprocess.TimeoutExpired):
        pass
    return results
