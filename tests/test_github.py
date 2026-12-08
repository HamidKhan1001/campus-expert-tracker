"""The pull request line must never crash the tracker, whatever is wrong with GitHub."""
import subprocess
import unittest
from unittest import mock

import helpers
from campus_tracker import github


def fake_run(code, stderr="", stdout=""):
    return mock.patch("campus_tracker.github.subprocess.run",
                      return_value=mock.Mock(returncode=code, stderr=stderr, stdout=stdout))


GH = mock.patch("campus_tracker.github.shutil.which", return_value="/usr/bin/gh")


class Classify(unittest.TestCase):
    def test_not_logged_in(self):
        text, hint = github.classify_gh_failure("To get started with GitHub CLI, please run:  gh auth login")
        self.assertIn("not logged in", text)
        self.assertIn("gh auth login", hint)

    def test_no_access(self):
        text, hint = github.classify_gh_failure("GraphQL: Could not resolve to a Repository with the name 'a/b'.")
        self.assertIn("cannot find", text)
        self.assertIn("gh auth switch", hint)

    def test_offline(self):
        text, _ = github.classify_gh_failure("dial tcp: lookup api.github.com: no such host / timeout")
        self.assertIn("offline", text)

    def test_unknown_is_still_readable(self):
        text, hint = github.classify_gh_failure("something strange")
        self.assertIn("something strange", text)
        self.assertIn("gh auth status", hint)


class PullRequest(unittest.TestCase):
    def setUp(self):
        self.repo = helpers.demo_repo()

    def test_lookup_off(self):
        self.assertFalse(github.pr_info(self.repo, use_gh=False)["known"])

    def test_gh_not_installed(self):
        with mock.patch("campus_tracker.github.shutil.which", return_value=None):
            pr = github.pr_info(self.repo)
        self.assertFalse(pr["known"])
        self.assertIn("not installed", pr["text"])
        self.assertIn("cli.github.com", pr["hint"])

    def test_not_logged_in_does_not_crash(self):
        with GH, fake_run(1, stderr="gh auth login"):
            pr = github.pr_info(self.repo)
        self.assertEqual(pr["state"], "unknown")
        self.assertIn("gh auth login", pr["hint"])

    def test_timeout_is_handled(self):
        with GH, mock.patch("campus_tracker.github.subprocess.run",
                            side_effect=subprocess.TimeoutExpired("gh", 30)):
            pr = github.pr_info(self.repo)
        self.assertIn("too long", pr["text"])

    def test_garbage_answer_is_handled(self):
        with GH, fake_run(0, stdout="<html>"):
            self.assertFalse(github.pr_info(self.repo)["known"])

    def test_no_pr_yet(self):
        with GH, fake_run(0, stdout="[]"):
            self.assertEqual(github.pr_info(self.repo)["state"], "none")

    def test_open_pr(self):
        body = '[{"number": 7, "state": "OPEN", "url": "https://x/7", "reviewDecision": "", "isDraft": false}]'
        with GH, fake_run(0, stdout=body):
            pr = github.pr_info(self.repo)
        self.assertTrue(pr["known"])
        self.assertIn("PR #7 is open", pr["text"])


class Identity(unittest.TestCase):
    def test_falls_back_to_folder_name(self):
        repo = helpers.demo_repo()
        self.assertEqual(github.repo_identity(repo, use_gh=False), ("", "trainee-26-demo", ""))


if __name__ == "__main__":
    unittest.main()
