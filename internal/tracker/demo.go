package tracker

import (
	"fmt"
	"os"
	"os/exec"
	"path/filepath"
	"strings"
)

// DemoTemplate is a made-up exercise file, like the real training templates.
const DemoTemplate = "## Introduction to this exercise\nSome intro text from the template.\n\n" +
	"# Module: Exercise\n## Section one\n<!-- template question -->\n\n" +
	"## Section two\n<!-- another question -->\n\n" +
	"<!-- be sure to delete this last section before submitting -->\n" +
	"# Submitting the exercise\n- Commit the changes.\n"

// MakeDemoRepo builds a throwaway repo where one exercise is ready, one is a
// draft and the rest are untouched, so anyone can try the tracker.
func MakeDemoRepo(path string) error {
	git := func(args ...string) error {
		cmd := exec.Command("git", append([]string{"-c", "user.name=Demo", "-c", "user.email=demo@example.com"}, args...)...)
		cmd.Dir = path
		if out, err := cmd.CombinedOutput(); err != nil {
			return fmt.Errorf("git %s: %v: %s", strings.Join(args, " "), err, out)
		}
		return nil
	}
	if err := os.MkdirAll(path, 0o755); err != nil {
		return err
	}
	if err := git("init", "-q", "-b", "main"); err != nil {
		return err
	}
	for _, m := range Modules {
		d := filepath.Join(path, "submissions", m.Folder)
		if err := os.MkdirAll(d, 0o755); err != nil {
			return err
		}
		if m.Folder != QuizFolder {
			if err := os.WriteFile(filepath.Join(d, "exercise.md"), []byte(DemoTemplate), 0o644); err != nil {
				return err
			}
		}
	}
	if err := git("add", "-A"); err != nil {
		return err
	}
	if err := git("commit", "-q", "-m", "Initial template"); err != nil {
		return err
	}
	words := strings.TrimSpace(strings.Repeat("sample ", 200))
	ready := "# Module: Exercise\n## Section one\n" + words + "\n\n## Section two\n" + words + "\n"
	draft := strings.Replace(DemoTemplate, "<!-- template question -->",
		strings.TrimSpace(strings.Repeat("draft ", 60)), 1)
	if err := os.WriteFile(filepath.Join(path, "submissions/01-introduction/exercise.md"), []byte(ready), 0o644); err != nil {
		return err
	}
	if err := os.WriteFile(filepath.Join(path, "submissions/02-inclusive-communities/exercise.md"), []byte(draft), 0o644); err != nil {
		return err
	}
	if err := git("add", "-A"); err != nil {
		return err
	}
	return git("commit", "-q", "-m", "Work in progress")
}
