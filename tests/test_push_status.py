import subprocess
import unittest
from unittest import mock

import helpers
from campus_tracker import cli, github
from campus_tracker.config import MODULES
from campus_tracker.render import render
from campus_tracker.report import build_export


class PushStatus(unittest.TestCase):
    def setUp(self):
        self.repo = helpers.demo_repo()
        self.folder = "01-introduction"
        self.file = self.repo / "submissions" / self.folder / "exercise.md"
        self.git("update-ref", "refs/remotes/origin/submissions", "HEAD")

    def git(self, *args):
        return subprocess.run(
            ["git", "-c", "user.name=Test", "-c", "user.email=test@example.com", *args],
            cwd=self.repo, capture_output=True, check=True,
        ).stdout

    def files(self):
        return github.submission_files(self.repo, self.folder)

    def test_same_content_is_pushed_without_changing_repo(self):
        before = self.git("status", "--porcelain")
        head = self.git("rev-parse", "HEAD")
        self.assertEqual(self.files(), [{"name": "exercise.md", "pushed": True}])
        self.assertEqual(self.git("status", "--porcelain"), before)
        self.assertEqual(self.git("rev-parse", "HEAD"), head)

    def test_worktree_staged_and_committed_changes_are_not_pushed(self):
        self.file.write_text("private test answer", encoding="utf-8")
        self.assertFalse(self.files()[0]["pushed"])
        self.git("add", "-A")
        self.assertFalse(self.files()[0]["pushed"])
        self.git("commit", "-qm", "Local edit")
        self.assertFalse(self.files()[0]["pushed"])
        self.git("update-ref", "refs/remotes/origin/submissions", "HEAD")
        self.assertTrue(self.files()[0]["pushed"])

    def test_new_untracked_files_and_quiz_screenshots(self):
        new = self.file.with_name("extra space.md")
        new.write_text("private test answer", encoding="utf-8")
        self.assertEqual(self.files(), [
            {"name": "exercise.md", "pushed": True},
            {"name": "extra space.md", "pushed": False},
        ])
        quiz = self.repo / "submissions" / "05-git-quiz" / "results.png"
        quiz.write_bytes(b"synthetic image")
        self.assertEqual(github.submission_files(self.repo, "05-git-quiz"), [
            {"name": "results.png", "pushed": False},
        ])

    def test_missing_remote_ref_is_unknown(self):
        self.git("update-ref", "-d", "refs/remotes/origin/submissions")
        self.assertEqual(self.files(), [])

    def test_git_failure_is_unknown(self):
        with mock.patch("campus_tracker.github.subprocess.run", side_effect=OSError):
            self.assertEqual(self.files(), [])
        with mock.patch("campus_tracker.github.subprocess.run",
                        side_effect=subprocess.TimeoutExpired("git", 10)):
            self.assertEqual(self.files(), [])

    def test_cli_shows_each_file_and_keeps_exports_private(self):
        import contextlib
        import io
        import json
        import tempfile
        from pathlib import Path

        self.file.write_text("private test answer", encoding="utf-8")
        with tempfile.TemporaryDirectory() as folder:
            output = Path(folder) / "page.html"
            export = Path(folder) / "summary.json"
            stdout = io.StringIO()
            with contextlib.redirect_stdout(stdout):
                cli.main([str(self.repo), "--no-pr", "--no-history", "-o", str(output),
                          "--export", str(export)])
            self.assertIn("exercise.md: not pushed", stdout.getvalue())
            self.assertIn("exercise.md: not pushed", output.read_text())
            self.assertNotIn("private test answer", output.read_text())
            self.assertNotIn("private test answer", export.read_text())
            self.assertTrue(all("files" not in item for item in json.loads(export.read_text())["modules"]))

    def test_hidden_and_ignored_files_are_excluded(self):
        directory = self.file.parent
        (directory / ".DS_Store").write_text("metadata")
        (directory / "debug.log").write_text("ignored")
        (self.repo / ".gitignore").write_text("*.log\n")
        hidden = directory / ".hidden"
        hidden.mkdir()
        (hidden / "answer.md").write_text("hidden")
        self.assertEqual(self.files(), [{"name": "exercise.md", "pushed": True}])

    def test_page_escapes_names_and_export_excludes_file_details(self):
        results = [{"status": "Ready", "note": "Done", "files": [
            {"name": "<test>.md", "pushed": False}]} for _ in MODULES]
        pr = {"text": "Lookup off", "state": "unknown"}
        page = render(results, pr, "main", ("owner", "repo", "private"))
        self.assertIn("&lt;test&gt;.md: not pushed", page)
        self.assertNotIn("<test>.md", page)
        exported = build_export(results, pr, ("owner", "repo", "private"))
        self.assertTrue(all("files" not in module for module in exported["modules"]))


if __name__ == "__main__":
    unittest.main()
