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


class QuizModule(unittest.TestCase):
    def test_screenshot_makes_quiz_ready(self):
        tmp = Path(tempfile.mkdtemp())
        tracker.make_demo_repo(tmp)
        tracker.REPO = tmp
        (tmp / "submissions/05-git-quiz/results.png").write_bytes(b"x")
        self.assertEqual(tracker.check_module("05-git-quiz")["status"], "Ready")


if __name__ == "__main__":
    unittest.main()
