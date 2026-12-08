#!/usr/bin/env python3
"""Local progress tracker for the Campus Expert training repo.

Reads your own training repo on disk (and your PR through the `gh` CLI if it
is installed and logged in). Nothing is uploaded anywhere; it writes one
HTML file you open in your browser.

Usage:
    python3 tracker.py                      # run inside your training repo
    python3 tracker.py path/to/your/repo    # or point at it
    python3 tracker.py -o progress.html     # choose the output file
"""
import argparse
import html
import json
import re
import subprocess
import sys
from datetime import date
from pathlib import Path

_ap = argparse.ArgumentParser(description="Local progress tracker for the Campus Expert training.")
_ap.add_argument("repo", nargs="?", default=".", help="path to your training repo (default: current folder)")
_ap.add_argument("-o", "--out", default=None, help="output HTML file (default: tracker.html next to this script)")
_args = _ap.parse_args()
REPO = Path(_args.repo).expanduser().resolve()
OUT = Path(_args.out).expanduser() if _args.out else Path(__file__).resolve().with_name("tracker.html")

MODULES = [
    ("01-introduction", "Introduction", "Community assessment"),
    ("02-inclusive-communities", "Inclusive Communities", "Inclusion analysis"),
    ("03-information-design", "Information Design", "Workshop design"),
    ("04-public-speaking", "Public Speaking", "Talk proposal (slides and recording come after approval)"),
    ("05-git-quiz", "Git Quiz", "Quiz, 90% or more, screenshot named results"),
    ("06-community-impact", "Community Impact", "Impact proposal"),
]
MIN_WORDS = 150  # below this, a finished-looking file is still probably too thin


def written_words(text: str) -> int:
    """Count words you wrote: template comments, intro and submit sections removed."""
    text = re.sub(r"<!--.*?-->", "", text, flags=re.S)
    text = re.sub(r"^##? Introduction to this exercise.*?(?=^# )", "", text, flags=re.S | re.M)
    text = re.sub(r"^# Submitting the exercise.*\Z", "", text, flags=re.S | re.M)
    lines = [ln for ln in text.splitlines() if not ln.lstrip().startswith("#")]
    return len(re.findall(r"\w+", " ".join(lines)))


def leftovers(text: str) -> list[str]:
    left = []
    n = text.count("<!--")
    if n:
        left.append(f"{n} template comment(s) still in the file")
    if re.search(r"Introduction to this exercise", text):
        left.append("intro section at the top not deleted")
    if re.search(r"# Submitting the exercise", text):
        left.append("'Submitting the exercise' section not deleted")
    return left


def original_text(path: Path) -> str:
    """The file as it was in the repo's first commit (the untouched template)."""
    try:
        root = subprocess.run(["git", "rev-list", "--max-parents=0", "HEAD"], cwd=REPO,
                              capture_output=True, text=True, timeout=10).stdout.split()[0]
        rel = path.relative_to(REPO).as_posix()
        return subprocess.run(["git", "show", f"{root}:{rel}"], cwd=REPO,
                              capture_output=True, text=True, timeout=10).stdout
    except (OSError, IndexError, subprocess.TimeoutExpired):
        return ""


def check_module(folder: str) -> dict:
    d = REPO / "submissions" / folder
    files = sorted(d.glob("*.md")) if d.exists() else []
    if folder == "05-git-quiz":
        shot = [p for p in d.glob("results.*") if p.suffix.lower() in {".png", ".jpg", ".jpeg"}]
        if shot:
            return {"status": "Ready", "note": f"{shot[0].name} found. Check the score is 90% or more."}
        return {"status": "Not started", "note": "No results.png/.jpg in the folder yet."}
    if not files:
        return {"status": "Not started", "note": "File not found."}
    text = files[0].read_text(encoding="utf-8")
    orig = original_text(files[0])
    words, left = max(0, written_words(text) - written_words(orig)), leftovers(text)
    if text.strip() == orig.strip() or words < 30:
        return {"status": "Not started", "note": "Still the empty template.", "words": words}
    if left:
        return {"status": "Draft", "note": "; ".join(left), "words": words}
    if words < MIN_WORDS:
        return {"status": "Draft", "note": f"Only {words} words, probably too thin.", "words": words}
    return {"status": "Ready", "note": f"{words} words written, template cleaned up.", "words": words}


def pr_info() -> dict:
    try:
        out = subprocess.run(
            ["gh", "pr", "list", "--head", "submissions", "--state", "all",
             "--json", "number,state,url,reviewDecision,isDraft"],
            cwd=REPO, capture_output=True, text=True, timeout=30,
        )
        prs = json.loads(out.stdout or "[]") if out.returncode == 0 else None
    except (OSError, subprocess.TimeoutExpired, ValueError):
        prs = None
    if prs is None:
        return {"known": False, "text": "Could not reach GitHub (is gh logged in as the right account?)."}
    if not prs:
        return {"known": True, "text": "No pull request opened yet.", "state": "none"}
    pr = prs[0]
    text = f"PR #{pr['number']} is {pr['state'].lower()}"
    if pr.get("reviewDecision"):
        text += f", review: {pr['reviewDecision'].lower().replace('_', ' ')}"
    return {"known": True, "text": text, "state": pr["state"], "url": pr["url"]}


def repo_identity() -> tuple[str, str, str]:
    """(owner, name, visibility) from the git remote and gh; falls back to the folder name."""
    owner, name = "", REPO.name
    try:
        url = subprocess.run(["git", "remote", "get-url", "origin"], cwd=REPO, capture_output=True,
                             text=True, timeout=10).stdout.strip()
        m = re.search(r"[:/]([^/:]+)/([^/]+?)(?:\.git)?$", url)
        if m:
            owner, name = m.group(1), m.group(2)
    except (OSError, subprocess.TimeoutExpired):
        pass
    vis = ""
    try:
        out = subprocess.run(["gh", "repo", "view", "--json", "isPrivate"], cwd=REPO, capture_output=True,
                             text=True, timeout=20)
        if out.returncode == 0:
            vis = "Private" if json.loads(out.stdout).get("isPrivate") else "Public"
    except (OSError, subprocess.TimeoutExpired, ValueError):
        pass
    return owner, name, vis


def git_summary() -> str:
    try:
        r = subprocess.run(["git", "status", "-sb"], cwd=REPO, capture_output=True, text=True, timeout=10)
        first = r.stdout.splitlines()[0] if r.stdout else ""
        dirty = len(r.stdout.splitlines()) - 1
        return f"{first}  ({dirty} uncommitted file(s))"
    except OSError:
        return ""


CSS = """
:root{color-scheme:light dark;--bg:#fff;--subtle:#f6f8fa;--border:#d0d7de;--fg:#1f2328;--muted:#656d76;
--green:#1a7f37;--green-bg:#dafbe1;--attn:#9a6700;--attn-bg:#fff8c5;--gray:#6e7781;--gray-bg:#eaeef2;
--blue:#0969da;--purple:#8250df;--header:#24292f}
@media (prefers-color-scheme:dark){:root{--bg:#0d1117;--subtle:#161b22;--border:#30363d;--fg:#e6edf3;--muted:#7d8590;
--green:#3fb950;--green-bg:#12261e;--attn:#d29922;--attn-bg:#272115;--gray:#7d8590;--gray-bg:#21262d;
--blue:#4493f8;--purple:#a371f7;--header:#161b22}}
*{box-sizing:border-box}
body{margin:0;background:var(--bg);color:var(--fg);font:14px/1.5 -apple-system,BlinkMacSystemFont,"Segoe UI","Noto Sans",Helvetica,Arial,sans-serif}
a{color:var(--blue);text-decoration:none}a:hover{text-decoration:underline}
.top{background:var(--header);color:#fff;padding:14px 24px;display:flex;align-items:center;gap:12px}
.top svg{fill:#fff}.top b{font-weight:600}.top span{opacity:.7}
.wrap{max-width:880px;margin:0 auto;padding:24px 16px 48px}
.repo{display:flex;align-items:center;gap:8px;font-size:20px;margin:0 0 4px;flex-wrap:wrap}
.repo .sl{color:var(--muted)}.repo a{font-weight:600}
.pill{border:1px solid var(--border);border-radius:2em;padding:0 7px;font-size:12px;font-weight:500;color:var(--muted);line-height:18px}
.sub{color:var(--muted);margin:0 0 20px}
.box{border:1px solid var(--border);border-radius:6px;margin:0 0 20px;overflow:hidden}
.box>h2{margin:0;padding:12px 16px;background:var(--subtle);border-bottom:1px solid var(--border);font-size:14px;font-weight:600}
.pad{padding:16px}
.bigpct{font-size:32px;font-weight:600;line-height:1}
.segs{display:flex;gap:4px;margin:12px 0 8px}
.seg{height:8px;flex:1;border-radius:4px;background:var(--gray-bg)}
.seg.ready{background:var(--green)}.seg.draft{background:var(--attn)}
.stats{display:flex;gap:16px;color:var(--muted);flex-wrap:wrap}
.dot{display:inline-block;width:8px;height:8px;border-radius:50%;margin-right:6px}
.row{display:flex;gap:12px;padding:12px 16px;border-top:1px solid var(--border);align-items:flex-start}
.box>.row:first-of-type{border-top:0}
.row svg{flex:none;margin-top:3px}
.row .main{flex:1;min-width:0}.row .t{font-weight:600}.row .d{color:var(--muted);font-size:12px}
.row .n{color:var(--muted);font-size:12px;margin-top:2px}
.lbl{flex:none;border-radius:2em;padding:0 10px;font-size:12px;font-weight:500;line-height:22px;border:1px solid transparent}
.lbl.ready{color:var(--green);background:var(--green-bg);border-color:var(--green)}
.lbl.draft{color:var(--attn);background:var(--attn-bg);border-color:var(--attn)}
.lbl.not{color:var(--gray);background:var(--gray-bg);border-color:var(--border)}
.task{display:flex;gap:8px;padding:6px 16px;align-items:center}
.task input{margin:0}
.state{display:inline-flex;align-items:center;gap:6px;border-radius:2em;padding:4px 12px;color:#fff;font-weight:500}
.state.open{background:#1f883d}.state.merged{background:#8250df}.state.closed{background:#cf222e}.state.none{background:var(--gray)}
code{font:12px ui-monospace,SFMono-Regular,Menlo,monospace;background:var(--gray-bg);padding:2px 6px;border-radius:6px}
.foot{color:var(--muted);font-size:12px}
"""

MARK = '<svg height="28" viewBox="0 0 16 16" width="28" aria-hidden="true"><path d="M8 0C3.58 0 0 3.58 0 8c0 3.54 2.29 6.53 5.47 7.59.4.07.55-.17.55-.38 0-.19-.01-.82-.01-1.49-2.01.37-2.53-.49-2.69-.94-.09-.23-.48-.94-.82-1.13-.28-.15-.68-.52-.01-.53.63-.01 1.08.58 1.23.82.72 1.21 1.87.87 2.33.66.07-.52.28-.87.51-1.07-1.78-.2-3.64-.89-3.64-3.95 0-.87.31-1.59.82-2.15-.08-.2-.36-1.02.08-2.12 0 0 .67-.21 2.2.82.64-.18 1.32-.27 2-.27.68 0 1.36.09 2 .27 1.53-1.04 2.2-.82 2.2-.82.44 1.1.16 1.92.08 2.12.51.56.82 1.27.82 2.15 0 3.07-1.87 3.75-3.65 3.95.29.25.54.73.54 1.48 0 1.07-.01 1.93-.01 2.2 0 .21.15.46.55.38A8.013 8.013 0 0016 8c0-4.42-3.58-8-8-8z"/></svg>'
ICON = {
    "Ready": '<svg width="16" height="16" viewBox="0 0 16 16" fill="var(--green)"><path d="M8 16A8 8 0 108 0a8 8 0 000 16zm3.78-9.72a.751.751 0 00-.018-1.042.751.751 0 00-1.042-.018L6.75 9.19 5.28 7.72a.751.751 0 00-1.042.018.751.751 0 00-.018 1.042l2 2a.75.75 0 001.06 0z"/></svg>',
    "Draft": '<svg width="16" height="16" viewBox="0 0 16 16" fill="var(--attn)"><path d="M8 0a8 8 0 100 16A8 8 0 008 0zM1.5 8a6.5 6.5 0 1113 0 6.5 6.5 0 01-13 0z"/><path d="M8 4a4 4 0 100 8 4 4 0 000-8z"/></svg>',
    "Not started": '<svg width="16" height="16" viewBox="0 0 16 16" fill="var(--gray)"><path d="M8 0a8 8 0 100 16A8 8 0 008 0zM1.5 8a6.5 6.5 0 1113 0 6.5 6.5 0 01-13 0z"/></svg>',
}
CLS = {"Ready": "ready", "Draft": "draft", "Not started": "not"}


def render(results, pr, gitline, ident) -> str:
    esc = html.escape
    total = len(results)
    ready = sum(1 for r in results if r["status"] == "Ready")
    drafts = sum(1 for r in results if r["status"] == "Draft")
    pct = round(100 * ready / total)
    segs = "".join(f"<div class='seg {CLS[r['status']] if r['status'] != 'Not started' else ''}'></div>" for r in results)
    rows = ""
    for (folder, title, what), r in zip(MODULES, results):
        rows += (
            f"<div class='row'>{ICON[r['status']]}<div class='main'>"
            f"<div class='t'>{esc(title)}</div><div class='d'>{esc(what)}</div>"
            f"<div class='n'>{esc(r['note'])}</div></div>"
            f"<span class='lbl {CLS[r['status']]}'>{r['status']}</span></div>"
        )
    tasks = ""
    for (_, title, _), r in zip(MODULES, results):
        done = r["status"] == "Ready"
        tasks += f"<label class='task'><input type='checkbox' disabled {'checked' if done else ''}> {esc(title)}</label>"
    tasks += "<label class='task'><input type='checkbox' disabled> Module 7: request the review once all six are in the pull request</label>"
    owner_html = f"<span>{esc(ident[0])}</span><span class='sl'>/</span>" if ident[0] else ""
    vis_html = f"<span class='pill'>{esc(ident[2])}</span>" if ident[2] else ""
    state = pr.get("state", "none")
    cls = {"OPEN": "open", "MERGED": "merged", "CLOSED": "closed"}.get(state, "none")
    link = f" <a href='{esc(pr['url'])}'>View on GitHub</a>" if pr.get("url") else ""
    return (
        "<!doctype html><html lang='en'><head><meta charset='utf-8'>"
        "<meta name='viewport' content='width=device-width,initial-scale=1'>"
        "<title>Campus Expert training tracker</title><style>" + CSS + "</style></head><body>"
        f"<div class='top'>{MARK}<b>Campus Expert</b><span>training tracker</span></div>"
        "<div class='wrap'>"
        f"<h1 class='repo'>{owner_html}<a>{esc(ident[1])}</a>{vis_html}</h1>"
        f"<p class='sub'>Generated {date.today().isoformat()} from your local repo. Only you see this.</p>"
        "<div class='box'><h2>Overall progress</h2><div class='pad'>"
        f"<div class='bigpct'>{pct}%</div><div class='segs'>{segs}</div>"
        f"<div class='stats'><span><i class='dot' style='background:var(--green)'></i>{ready} ready</span>"
        f"<span><i class='dot' style='background:var(--attn)'></i>{drafts} in draft</span>"
        f"<span><i class='dot' style='background:var(--gray)'></i>{total - ready - drafts} not started</span></div></div></div>"
        f"<div class='box'><h2>Exercises</h2>{rows}</div>"
        f"<div class='box'><h2>What is left</h2><div style='padding:8px 0'>{tasks}</div></div>"
        "<div class='box'><h2>Pull request</h2><div class='pad'>"
        f"<span class='state {cls}'>{esc(pr['text'])}</span>{link}</div></div>"
        f"<div class='box'><h2>Branch</h2><div class='pad'><code>{esc(gitline)}</code></div></div>"
        "<p class='foot'>Status comes from simple checks (word count, leftover template parts), not from a reviewer. "
        "Only the program manager decides what is approved.</p></div></body></html>"
    )


def main() -> None:
    if not (REPO / "submissions").exists():
        sys.exit(f"No 'submissions' folder in {REPO}. Run this inside your training repo, or pass its path.")
    results = [check_module(f) for f, _, _ in MODULES]
    OUT.write_text(render(results, pr_info(), git_summary(), repo_identity()), encoding="utf-8")
    print(f"Wrote {OUT}")
    for (_, title, _), r in zip(MODULES, results):
        print(f"  {r['status']:<12} {title}: {r['note']}")


if __name__ == "__main__":
    main()
