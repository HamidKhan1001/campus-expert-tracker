package tracker

import (
	"bytes"
	"context"
	"encoding/json"
	"errors"
	"fmt"
	"os/exec"
	"regexp"
	"strings"
	"time"
)

var errTimeout = errors.New("timed out")

type cmdResult struct {
	Stdout, Stderr string
	Code           int
}

// lookPath and runCmd are variables so tests can replace them.
var lookPath = exec.LookPath

var runCmd = func(dir string, timeout time.Duration, name string, args ...string) (cmdResult, error) {
	ctx, cancel := context.WithTimeout(context.Background(), timeout)
	defer cancel()
	cmd := exec.CommandContext(ctx, name, args...)
	cmd.Dir = dir
	var so, se bytes.Buffer
	cmd.Stdout, cmd.Stderr = &so, &se
	err := cmd.Run()
	res := cmdResult{Stdout: so.String(), Stderr: se.String()}
	if ctx.Err() == context.DeadlineExceeded {
		return res, errTimeout
	}
	if err != nil {
		var ee *exec.ExitError
		if errors.As(err, &ee) {
			res.Code = ee.ExitCode()
			return res, nil
		}
		return res, err
	}
	return res, nil
}

func containsAny(s string, keys ...string) bool {
	for _, k := range keys {
		if strings.Contains(s, k) {
			return true
		}
	}
	return false
}

// ClassifyGhFailure turns a gh error into a plain explanation and a next step.
func ClassifyGhFailure(stderr string) (text, hint string) {
	low := strings.ToLower(stderr)
	switch {
	case containsAny(low, "not logged in", "gh auth login", "authentication", "bad credentials", "http 401"):
		return "You are not logged in to the GitHub CLI, so the pull request line is skipped.",
			"Run `gh auth login`, or use --no-pr to hide this line."
	case containsAny(low, "could not resolve to a repository", "http 404", "not found"):
		return "GitHub cannot find this repo with your current login.",
			"Run `gh auth status`. If you have several accounts, use `gh auth switch` to pick the one that can see your training repo."
	case containsAny(low, "no git remotes", "none of the git remotes", "no remote"):
		return "This repo has no GitHub remote yet, so there is no pull request to look up.",
			"Push your repo to GitHub first, or use --no-pr."
	case containsAny(low, "could not resolve host", "dial tcp", "timeout", "timed out", "network", "connection"):
		return "Could not reach GitHub. You may be offline.",
			"Check your connection and run it again, or use --no-pr."
	}
	detail := []rune(strings.Join(strings.Fields(stderr), " "))
	if len(detail) > 120 {
		detail = detail[:120]
	}
	extra := ""
	if len(detail) > 0 {
		extra = ": " + string(detail)
	}
	return fmt.Sprintf("The GitHub CLI reported a problem%s.", extra),
		"Run `gh auth status` to check your login, or use --no-pr."
}

// PR describes the pull request line. Known is false when GitHub could not be asked.
type PR struct {
	Known bool
	State string
	Text  string
	Hint  string
	URL   string
}

func unknownPR(text, hint string) PR {
	return PR{State: "unknown", Text: text, Hint: hint}
}

// PullRequest looks up the pull request from the submissions branch. It never fails:
// every problem becomes a readable message.
func PullRequest(repo string, useGH bool) PR {
	if !useGH {
		return unknownPR("Pull request lookup is off (demo or --no-pr).", "")
	}
	if _, err := lookPath("gh"); err != nil {
		return unknownPR("The GitHub CLI (gh) is not installed, so the pull request line is skipped.",
			"Install it from https://cli.github.com/ and run `gh auth login`, or use --no-pr to hide this line.")
	}
	out, err := runCmd(repo, 30*time.Second, "gh", "pr", "list", "--head", "submissions", "--state", "all",
		"--json", "number,state,url,reviewDecision,isDraft")
	if errors.Is(err, errTimeout) {
		return unknownPR("GitHub took too long to answer.", "Try again in a moment, or use --no-pr.")
	}
	if err != nil {
		return unknownPR("Could not run the GitHub CLI.", "Use --no-pr to hide this line.")
	}
	if out.Code != 0 {
		msg := out.Stderr
		if msg == "" {
			msg = out.Stdout
		}
		text, hint := ClassifyGhFailure(msg)
		return unknownPR(text, hint)
	}
	body := strings.TrimSpace(out.Stdout)
	if body == "" {
		body = "[]"
	}
	var prs []struct {
		Number         int    `json:"number"`
		State          string `json:"state"`
		URL            string `json:"url"`
		ReviewDecision string `json:"reviewDecision"`
	}
	if json.Unmarshal([]byte(body), &prs) != nil {
		return unknownPR("GitHub gave an answer the tracker could not read.", "Use --no-pr to hide this line.")
	}
	if len(prs) == 0 {
		return PR{Known: true, State: "none", Text: "No pull request opened yet."}
	}
	p := prs[0]
	text := fmt.Sprintf("PR #%d is %s", p.Number, strings.ToLower(p.State))
	if p.ReviewDecision != "" {
		text += ", review: " + strings.ReplaceAll(strings.ToLower(p.ReviewDecision), "_", " ")
	}
	return PR{Known: true, State: p.State, Text: text, URL: p.URL}
}

// Identity is who owns the repo and what it is called.
type Identity struct {
	Owner, Name, Visibility string
}

var reRemote = regexp.MustCompile(`[:/]([^/:]+)/([^/]+?)(?:\.git)?$`)

// RepoIdentity reads the owner and name from the git remote and the visibility
// from gh. It falls back to the folder name.
func RepoIdentity(repo string, useGH bool) Identity {
	id := Identity{Name: baseName(repo)}
	if out, err := runCmd(repo, 10*time.Second, "git", "remote", "get-url", "origin"); err == nil {
		if m := reRemote.FindStringSubmatch(strings.TrimSpace(out.Stdout)); m != nil {
			id.Owner, id.Name = m[1], m[2]
		}
	}
	if !useGH {
		return id
	}
	if _, err := lookPath("gh"); err != nil {
		return id
	}
	out, err := runCmd(repo, 20*time.Second, "gh", "repo", "view", "--json", "isPrivate")
	if err != nil || out.Code != 0 {
		return id
	}
	var v struct {
		IsPrivate bool `json:"isPrivate"`
	}
	if json.Unmarshal([]byte(out.Stdout), &v) == nil {
		id.Visibility = "Public"
		if v.IsPrivate {
			id.Visibility = "Private"
		}
	}
	return id
}

// GitSummary is the branch line from `git status -sb` and a count of uncommitted files.
func GitSummary(repo string) string {
	out, err := runCmd(repo, 10*time.Second, "git", "status", "-sb")
	if err != nil {
		return ""
	}
	if strings.TrimSpace(out.Stdout) == "" {
		return ""
	}
	lines := strings.Split(strings.TrimRight(out.Stdout, "\n"), "\n")
	return fmt.Sprintf("%s  (%d uncommitted file(s))", lines[0], len(lines)-1)
}
