import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import tracker  # noqa: E402


class WordCounting(unittest.TestCase):
    def test_ignores_template_parts(self):
        text = tracker.DEMO_TEMPLATE
        self.assertEqual(tracker.written_words(text), 0)

    def test_counts_only_what_you_wrote(self):
        text = "# Title\n## Section\nthree words here\n<!-- ignored comment -->\n"
        self.assertEqual(tracker.written_words(text), 3)

    def test_leftovers_found(self):
        left = tracker.leftovers(tracker.DEMO_TEMPLATE)
        self.assertEqual(len(left), 3)

    def test_clean_file_has_no_leftovers(self):
        self.assertEqual(tracker.leftovers("# Title\nAll done.\n"), [])


class DemoRun(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.out = self.tmp / "out.html"
        self.exp = self.tmp / "summary.json"
        tracker.main(["--demo", "-o", str(self.out), "--export", str(self.exp)])
        self.summary = json.loads(self.exp.read_text())

    def statuses(self):
        return {m["id"]: m["status"] for m in self.summary["modules"]}

    def test_each_status_is_detected(self):
        s = self.statuses()
        self.assertEqual(s["01-introduction"], "Ready")
        self.assertEqual(s["02-inclusive-communities"], "Draft")
        self.assertEqual(s["03-information-design"], "Not started")
        self.assertEqual(s["05-git-quiz"], "Not started")

    def test_summary_counts_add_up(self):
        c = self.summary["summary"]
        self.assertEqual(c["ready"] + c["draft"] + c["not_started"], len(tracker.MODULES))
        self.assertEqual(c["percent"], round(100 * c["ready"] / len(tracker.MODULES)))

    def test_export_has_schema_and_no_answers(self):
        self.assertEqual(self.summary["schema"], tracker.SCHEMA)
        raw = self.exp.read_text()
        self.assertNotIn("sample", raw)   # the demo "answers" are the word "sample"
        self.assertNotIn("draft draft", raw)

    def test_html_written(self):
        html = self.out.read_text()
        self.assertIn("Overall progress", html)
        self.assertIn("trainee-26-demo", html)


class GitHubProblems(unittest.TestCase):
    """The pull request line must never crash the tracker, whatever is wrong with GitHub."""

    def setUp(self):
        tmp = Path(tempfile.mkdtemp())
        tracker.make_demo_repo(tmp)
        tracker.REPO = tmp
        tracker.USE_GH = True

    def tearDown(self):
        tracker.USE_GH = True

    def fake_run(self, code, stderr="", stdout=""):
        from unittest import mock
        return mock.patch("tracker.subprocess.run",
                          return_value=mock.Mock(returncode=code, stderr=stderr, stdout=stdout))

    def test_classify_not_logged_in(self):
        text, hint = tracker.classify_gh_failure("To get started with GitHub CLI, please run:  gh auth login")
        self.assertIn("not logged in", text)
        self.assertIn("gh auth login", hint)

    def test_classify_no_access(self):
        text, hint = tracker.classify_gh_failure("GraphQL: Could not resolve to a Repository with the name 'a/b'.")
        self.assertIn("cannot find", text)
        self.assertIn("gh auth switch", hint)

    def test_classify_offline(self):
        text, _ = tracker.classify_gh_failure("dial tcp: lookup api.github.com: no such host / timeout")
        self.assertIn("offline", text)

    def test_classify_unknown_is_still_readable(self):
        text, hint = tracker.classify_gh_failure("something strange")
        self.assertIn("something strange", text)
        self.assertIn("gh auth status", hint)

    def test_gh_not_installed(self):
        from unittest import mock
        with mock.patch("tracker.shutil.which", return_value=None):
            pr = tracker.pr_info()
        self.assertFalse(pr["known"])
        self.assertIn("not installed", pr["text"])
        self.assertIn("cli.github.com", pr["hint"])

    def test_not_logged_in_does_not_crash(self):
        from unittest import mock
        with mock.patch("tracker.shutil.which", return_value="/usr/bin/gh"), \
                self.fake_run(1, stderr="gh auth login"):
            pr = tracker.pr_info()
        self.assertFalse(pr["known"])
        self.assertEqual(pr["state"], "unknown")
        self.assertIn("gh auth login", pr["hint"])

    def test_timeout_is_handled(self):
        import subprocess
        from unittest import mock
        with mock.patch("tracker.shutil.which", return_value="/usr/bin/gh"), \
                mock.patch("tracker.subprocess.run", side_effect=subprocess.TimeoutExpired("gh", 30)):
            pr = tracker.pr_info()
        self.assertIn("too long", pr["text"])

    def test_garbage_answer_is_handled(self):
        from unittest import mock
        with mock.patch("tracker.shutil.which", return_value="/usr/bin/gh"), self.fake_run(0, stdout="<html>"):
            pr = tracker.pr_info()
        self.assertFalse(pr["known"])

    def test_works_when_a_pr_exists(self):
        from unittest import mock
        body = '[{"number": 7, "state": "OPEN", "url": "https://x/7", "reviewDecision": "", "isDraft": false}]'
        with mock.patch("tracker.shutil.which", return_value="/usr/bin/gh"), self.fake_run(0, stdout=body):
            pr = tracker.pr_info()
        self.assertTrue(pr["known"])
        self.assertIn("PR #7 is open", pr["text"])

    def test_whole_run_survives_without_gh(self):
        from unittest import mock
        tmp = Path(tempfile.mkdtemp())
        tracker.make_demo_repo(tmp / "r")
        with mock.patch("tracker.shutil.which", side_effect=lambda n: None if n == "gh" else "/usr/bin/git"):
            tracker.main([str(tmp / "r"), "-o", str(tmp / "o.html"), "--no-history"])
        html = (tmp / "o.html").read_text()
        self.assertIn("not installed", html)
        self.assertIn("Overall progress", html)


class QuizModule(unittest.TestCase):
    def test_screenshot_makes_quiz_ready(self):
        tmp = Path(tempfile.mkdtemp())
        tracker.make_demo_repo(tmp)
        tracker.REPO = tmp
        (tmp / "submissions/05-git-quiz/results.png").write_bytes(b"x")
        self.assertEqual(tracker.check_module("05-git-quiz")["status"], "Ready")


if __name__ == "__main__":
    unittest.main()
