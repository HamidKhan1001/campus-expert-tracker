import unittest

import helpers
from campus_tracker import checks
from campus_tracker.demo import DEMO_TEMPLATE


class WordCounting(unittest.TestCase):
    def test_ignores_template_parts(self):
        self.assertEqual(checks.written_words(DEMO_TEMPLATE), 0)

    def test_counts_only_what_you_wrote(self):
        text = "# Title\n## Section\nthree words here\n<!-- ignored comment -->\n"
        self.assertEqual(checks.written_words(text), 3)

    def test_leftovers_found(self):
        self.assertEqual(len(checks.leftovers(DEMO_TEMPLATE)), 3)

    def test_clean_file_has_no_leftovers(self):
        self.assertEqual(checks.leftovers("# Title\nAll done.\n"), [])


class Statuses(unittest.TestCase):
    def setUp(self):
        self.repo = helpers.demo_repo()

    def status(self, folder):
        return checks.check_module(self.repo, folder)["status"]

    def test_each_status_is_detected(self):
        self.assertEqual(self.status("01-introduction"), "Ready")
        self.assertEqual(self.status("02-inclusive-communities"), "Draft")
        self.assertEqual(self.status("03-information-design"), "Not started")

    def test_missing_file_is_not_started(self):
        (self.repo / "submissions/03-information-design/exercise.md").unlink()
        self.assertEqual(self.status("03-information-design"), "Not started")

    def test_screenshot_makes_quiz_ready(self):
        self.assertEqual(self.status("05-git-quiz"), "Not started")
        (self.repo / "submissions/05-git-quiz/results.png").write_bytes(b"x")
        self.assertEqual(self.status("05-git-quiz"), "Ready")


if __name__ == "__main__":
    unittest.main()
