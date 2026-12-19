package tracker

import (
	"os/exec"
	"path/filepath"
	"testing"
	"time"
)

// demoRepo builds a fresh sample repo in a temp folder.
func demoRepo(t *testing.T) string {
	t.Helper()
	path := filepath.Join(t.TempDir(), "trainee-26-demo")
	if err := MakeDemoRepo(path); err != nil {
		t.Fatal(err)
	}
	return path
}

// fakeCmd replaces runCmd for one test and puts it back afterwards.
func fakeCmd(t *testing.T, f func(name string, args []string) (cmdResult, error)) {
	t.Helper()
	old := runCmd
	runCmd = func(dir string, _ time.Duration, name string, args ...string) (cmdResult, error) {
		return f(name, args)
	}
	t.Cleanup(func() { runCmd = old })
}

// onlyGhMissing hides gh from PATH lookups but leaves git alone.
func onlyGhMissing(t *testing.T) {
	t.Helper()
	old := lookPath
	lookPath = func(name string) (string, error) {
		if name == "gh" {
			return "", exec.ErrNotFound
		}
		return "/usr/bin/" + name, nil
	}
	t.Cleanup(func() { lookPath = old })
}

// ghInstalled makes lookPath report gh as present.
func ghInstalled(t *testing.T) {
	t.Helper()
	old := lookPath
	lookPath = func(name string) (string, error) { return "/usr/bin/" + name, nil }
	t.Cleanup(func() { lookPath = old })
}
