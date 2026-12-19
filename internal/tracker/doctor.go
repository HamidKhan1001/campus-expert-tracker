package tracker

import (
	"fmt"
	"io"
	"os"
	"path/filepath"
	"regexp"
	"runtime"
	"time"
)

var reAccount = regexp.MustCompile(`account (\S+)`)

// Doctor checks what the tracker depends on and says how to fix what is missing.
func Doctor(repo string, w io.Writer) {
	ok := func(good bool, msg string) {
		tag := "  [ok]   "
		if !good {
			tag = "  [fix]  "
		}
		fmt.Fprintln(w, tag+msg)
	}
	fmt.Fprintf(w, "Campus Expert tracker %s checks\n", Version)
	ok(true, fmt.Sprintf("Tracker %s on %s/%s", Version, runtime.GOOS, runtime.GOARCH))
	if _, err := lookPath("git"); err != nil {
		ok(false, "Git is missing. Install it from https://git-scm.com/downloads")
	} else {
		ok(true, "Git is installed")
	}
	if _, err := lookPath("gh"); err != nil {
		ok(false, "GitHub CLI is not installed. It is optional, only for the pull request line. "+
			"Install from https://cli.github.com/, or run with --no-pr")
	} else {
		r, err := runCmd(repo, 30*time.Second, "gh", "auth", "status")
		who := reAccount.FindStringSubmatch(r.Stdout + r.Stderr)
		if err == nil && r.Code == 0 {
			suffix := ""
			if who != nil {
				suffix = " as " + who[1]
			}
			ok(true, "GitHub CLI is logged in"+suffix)
		} else {
			ok(false, "GitHub CLI is installed but not logged in. Run `gh auth login`, or use --no-pr")
		}
	}
	if _, err := os.Stat(filepath.Join(repo, "submissions")); err == nil {
		ok(true, "Found a submissions folder in "+repo)
	} else {
		ok(false, fmt.Sprintf("No 'submissions' folder in %s. Run this inside your training repo, or pass its path", repo))
	}
}
