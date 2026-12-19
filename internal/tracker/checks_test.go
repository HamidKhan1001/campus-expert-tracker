package tracker

import (
	"os"
	"path/filepath"
	"testing"
)

func TestWordCounting(t *testing.T) {
	if got := WrittenWords(DemoTemplate); got != 0 {
		t.Errorf("template parts should not count, got %d", got)
	}
	if got := WrittenWords("# Title\n## Section\nthree words here\n<!-- ignored comment -->\n"); got != 3 {
		t.Errorf("want 3 words, got %d", got)
	}
	if got := WrittenWords("# Title\nاردو میں لکھا ہوا جملہ\n"); got != 5 {
		t.Errorf("words in other scripts should count, got %d", got)
	}
}

func TestLeftovers(t *testing.T) {
	if got := Leftovers(DemoTemplate); len(got) != 3 {
		t.Errorf("want 3 leftovers, got %v", got)
	}
	if got := Leftovers("# Title\nAll done.\n"); len(got) != 0 {
		t.Errorf("clean file should have none, got %v", got)
	}
}

func status(t *testing.T, repo, folder string) string {
	t.Helper()
	return CheckModule(repo, folder).Status
}

func TestEachStatusIsDetected(t *testing.T) {
	repo := demoRepo(t)
	for folder, want := range map[string]string{
		"01-introduction":          StatusReady,
		"02-inclusive-communities": StatusDraft,
		"03-information-design":    StatusNotStarted,
	} {
		if got := status(t, repo, folder); got != want {
			t.Errorf("%s: want %s, got %s", folder, want, got)
		}
	}
}

func TestMissingFileIsNotStarted(t *testing.T) {
	repo := demoRepo(t)
	if err := os.Remove(filepath.Join(repo, "submissions/03-information-design/exercise.md")); err != nil {
		t.Fatal(err)
	}
	if got := status(t, repo, "03-information-design"); got != StatusNotStarted {
		t.Errorf("got %s", got)
	}
}

func TestScreenshotMakesQuizReady(t *testing.T) {
	repo := demoRepo(t)
	if got := status(t, repo, QuizFolder); got != StatusNotStarted {
		t.Fatalf("before the screenshot: %s", got)
	}
	if err := os.WriteFile(filepath.Join(repo, "submissions/05-git-quiz/results.png"), []byte("x"), 0o644); err != nil {
		t.Fatal(err)
	}
	if got := status(t, repo, QuizFolder); got != StatusReady {
		t.Errorf("after the screenshot: %s", got)
	}
}

func TestNotAGitRepoStillWorks(t *testing.T) {
	dir := t.TempDir()
	d := filepath.Join(dir, "submissions", "01-introduction")
	if err := os.MkdirAll(d, 0o755); err != nil {
		t.Fatal(err)
	}
	if err := os.WriteFile(filepath.Join(d, "a.md"), []byte("# Title\nA few words.\n"), 0o644); err != nil {
		t.Fatal(err)
	}
	if got := status(t, dir, "01-introduction"); got != StatusNotStarted {
		t.Errorf("got %s", got)
	}
}
