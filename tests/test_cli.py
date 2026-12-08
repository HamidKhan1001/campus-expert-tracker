import json
import tempfile
import unittest
from pathlib import Path
from unittest import mock

import helpers
from campus_tracker import __version__, cli
from campus_tracker.config import MODULES, SCHEMA
from campus_tracker.history import update_history
from campus_tracker.report import summarize


class DemoRun(unittest.TestCase):
    def setUp(self):
        self.tmp = Path(tempfile.mkdtemp())
        self.out = self.tmp / "out.html"
        self.exp = self.tmp / "summary.json"
        cli.main(["--demo", "-o", str(self.out), "--export", str(self.exp)])
        self.summary = json.loads(self.exp.read_text())

    def test_summary_counts_add_up(self):
        c = self.summary["summary"]
        self.assertEqual(c["ready"] + c["draft"] + c["not_started"], len(MODULES))
        self.assertEqual(c["percent"], round(100 * c["ready"] / len(MODULES)))

    def test_export_has_schema_and_no_answers(self):
        self.assertEqual(self.summary["schema"], SCHEMA)
        self.assertEqual(self.summary["tool_version"], __version__)
        raw = self.exp.read_text()
        self.assertNotIn("sample", raw)      # the demo "answers" are the word "sample"
        self.assertNotIn("draft draft", raw)

    def test_export_modules_match_config(self):
        self.assertEqual([m["id"] for m in self.summary["modules"]], [m.folder for m in MODULES])

    def test_html_written(self):
        html = self.out.read_text()
        self.assertIn("Overall progress", html)
        self.assertIn("trainee-26-demo", html)

    def test_page_is_not_written_into_the_repo(self):
        self.assertEqual(cli.default_out_dir().name, ".campus-tracker")


class Robustness(unittest.TestCase):
    def test_whole_run_survives_without_gh(self):
        repo = helpers.demo_repo()
        out = Path(tempfile.mkdtemp()) / "o.html"
        only_gh_missing = lambda name: None if name == "gh" else "/usr/bin/git"   # noqa: E731
        with mock.patch("shutil.which", side_effect=only_gh_missing):
            cli.main([str(repo), "-o", str(out), "--no-history"])
        html = out.read_text()
        self.assertIn("not installed", html)
        self.assertIn("Overall progress", html)

    def test_not_a_training_repo_exits_with_a_clear_message(self):
        with self.assertRaises(SystemExit) as e:
            cli.main([tempfile.mkdtemp()])
        self.assertIn("submissions", str(e.exception))

    def test_home_can_be_overridden(self):
        with mock.patch.dict("os.environ", {"CAMPUS_TRACKER_HOME": "/somewhere"}):
            self.assertEqual(cli.default_out_dir(), Path("/somewhere"))


class History(unittest.TestCase):
    def test_one_snapshot_per_day(self):
        d = Path(tempfile.mkdtemp())
        s = summarize([{"status": "Ready"}, {"status": "Draft"}])
        update_history(d, "r", s)
        hist = update_history(d, "r", s)
        self.assertEqual(len(hist), 1)

    def test_bad_history_file_is_ignored(self):
        d = Path(tempfile.mkdtemp())
        (d / "tracker-history-r.json").write_text("not json")
        self.assertEqual(len(update_history(d, "r", summarize([{"status": "Ready"}]))), 1)


if __name__ == "__main__":
    unittest.main()
