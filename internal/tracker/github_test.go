package tracker

import (
	"strings"
	"testing"
)

func contains(t *testing.T, got, want string) {
	t.Helper()
	if !strings.Contains(got, want) {
		t.Errorf("%q should contain %q", got, want)
	}
}

func TestClassify(t *testing.T) {
	text, hint := ClassifyGhFailure("To get started with GitHub CLI, please run:  gh auth login")
	contains(t, text, "not logged in")
	contains(t, hint, "gh auth login")

	text, hint = ClassifyGhFailure("GraphQL: Could not resolve to a Repository with the name 'a/b'.")
	contains(t, text, "cannot find")
	contains(t, hint, "gh auth switch")

	text, _ = ClassifyGhFailure("dial tcp: lookup api.github.com: no such host / timeout")
	contains(t, text, "offline")

	text, hint = ClassifyGhFailure("something strange")
	contains(t, text, "something strange")
	contains(t, hint, "gh auth status")
}

func ghReturns(t *testing.T, code int, stdout, stderr string) {
	t.Helper()
	ghInstalled(t)
	fakeCmd(t, func(string, []string) (cmdResult, error) {
		return cmdResult{Stdout: stdout, Stderr: stderr, Code: code}, nil
	})
}

func TestLookupOff(t *testing.T) {
	if PullRequest(demoRepo(t), false).Known {
		t.Error("lookup off should not be known")
	}
}

func TestGhNotInstalled(t *testing.T) {
	onlyGhMissing(t)
	pr := PullRequest(demoRepo(t), true)
	if pr.Known {
		t.Error("should not be known")
	}
	contains(t, pr.Text, "not installed")
	contains(t, pr.Hint, "cli.github.com")
}

func TestNotLoggedInDoesNotCrash(t *testing.T) {
	ghReturns(t, 1, "", "gh auth login")
	pr := PullRequest(demoRepo(t), true)
	if pr.State != "unknown" {
		t.Errorf("state %q", pr.State)
	}
	contains(t, pr.Hint, "gh auth login")
}

func TestTimeoutIsHandled(t *testing.T) {
	ghInstalled(t)
	fakeCmd(t, func(string, []string) (cmdResult, error) { return cmdResult{}, errTimeout })
	contains(t, PullRequest(demoRepo(t), true).Text, "too long")
}

func TestGarbageAnswerIsHandled(t *testing.T) {
	ghReturns(t, 0, "<html>", "")
	if PullRequest(demoRepo(t), true).Known {
		t.Error("garbage should not be known")
	}
}

func TestNoPRYet(t *testing.T) {
	ghReturns(t, 0, "[]", "")
	if got := PullRequest(demoRepo(t), true).State; got != "none" {
		t.Errorf("state %q", got)
	}
}

func TestOpenPR(t *testing.T) {
	ghReturns(t, 0, `[{"number": 7, "state": "OPEN", "url": "https://x/7", "reviewDecision": "REVIEW_REQUIRED", "isDraft": false}]`, "")
	pr := PullRequest(demoRepo(t), true)
	if !pr.Known {
		t.Fatal("should be known")
	}
	contains(t, pr.Text, "PR #7 is open, review: review required")
}

func TestIdentityFallsBackToFolderName(t *testing.T) {
	got := RepoIdentity(demoRepo(t), false)
	if got != (Identity{Name: "trainee-26-demo"}) {
		t.Errorf("got %+v", got)
	}
}

func TestIdentityReadsTheRemote(t *testing.T) {
	ghInstalled(t)
	fakeCmd(t, func(name string, args []string) (cmdResult, error) {
		if name == "git" {
			return cmdResult{Stdout: "git@github.com:someone/trainee-26-someone.git\n"}, nil
		}
		return cmdResult{Stdout: `{"isPrivate": true}`}, nil
	})
	got := RepoIdentity(t.TempDir(), true)
	if got != (Identity{"someone", "trainee-26-someone", "Private"}) {
		t.Errorf("got %+v", got)
	}
}
