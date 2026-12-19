package tracker

import (
	"encoding/json"
	"fmt"
	"io"
	"os"
	"path/filepath"
	"strings"
)

const usage = `usage: campus-tracker [options] [repo]

Local progress tracker for the Campus Expert training.

  repo               path to your training repo (default: current folder)

options:
  -o, --out FILE     output HTML file (default: tracker.html in ~/.campus-tracker)
  --export FILE      also write a statuses-only JSON summary you can choose to share
  --no-pr            do not ask GitHub about your pull request
  --no-history       do not keep a daily progress history
  --demo             run on a made-up sample repo (no training repo needed)
  --doctor           check git and your GitHub login, then exit
  --version          show the version
  -h, --help         show this help
`

type options struct {
	repo, out, export                            string
	noPR, noHistory, demo, doctor, version, help bool
}

func parseArgs(args []string) (options, error) {
	o := options{repo: "."}
	haveRepo := false
	value := func(i *int, name, inline string, hasInline bool) (string, error) {
		if hasInline {
			return inline, nil
		}
		if *i+1 >= len(args) {
			return "", fmt.Errorf("option %s needs a value", name)
		}
		*i++
		return args[*i], nil
	}
	for i := 0; i < len(args); i++ {
		a := args[i]
		if a == "--" {
			for _, rest := range args[i+1:] {
				if haveRepo {
					return o, fmt.Errorf("unexpected extra argument: %s", rest)
				}
				o.repo, haveRepo = rest, true
			}
			break
		}
		if !strings.HasPrefix(a, "-") || a == "-" {
			if haveRepo {
				return o, fmt.Errorf("unexpected extra argument: %s", a)
			}
			o.repo, haveRepo = a, true
			continue
		}
		name, inline, hasInline := a, "", false
		if k := strings.Index(a, "="); k > 0 && strings.HasPrefix(a, "--") {
			name, inline, hasInline = a[:k], a[k+1:], true
		}
		var err error
		switch name {
		case "-o", "--out":
			o.out, err = value(&i, name, inline, hasInline)
		case "--export":
			o.export, err = value(&i, name, inline, hasInline)
		case "--no-pr":
			o.noPR = true
		case "--no-history":
			o.noHistory = true
		case "--demo":
			o.demo = true
		case "--doctor":
			o.doctor = true
		case "--version":
			o.version = true
		case "-h", "--help":
			o.help = true
		default:
			err = fmt.Errorf("unknown option: %s", a)
		}
		if err != nil {
			return o, err
		}
	}
	return o, nil
}

func expandUser(p string) string {
	if p == "~" || strings.HasPrefix(p, "~/") {
		if home, err := os.UserHomeDir(); err == nil {
			return filepath.Join(home, p[1:])
		}
	}
	return p
}

func baseName(p string) string { return filepath.Base(filepath.Clean(p)) }

// DefaultOutDir is where pages are written unless you say otherwise. Never
// inside your training repo.
func DefaultOutDir() string {
	if d := os.Getenv("CAMPUS_TRACKER_HOME"); d != "" {
		return d
	}
	home, err := os.UserHomeDir()
	if err != nil {
		home = "."
	}
	return filepath.Join(home, ".campus-tracker")
}

// Run is the whole command. It returns the exit code.
func Run(args []string, stdout, stderr io.Writer) int {
	o, err := parseArgs(args)
	if err != nil {
		fmt.Fprintf(stderr, "campus-tracker: %v\n\n%s", err, usage)
		return 2
	}
	if o.help {
		fmt.Fprint(stdout, usage)
		return 0
	}
	if o.version {
		fmt.Fprintf(stdout, "campus-tracker %s\n", Version)
		return 0
	}
	fail := func(format string, a ...any) int {
		fmt.Fprintf(stderr, format+"\n", a...)
		return 1
	}

	out := filepath.Join(DefaultOutDir(), "tracker.html")
	if o.out != "" {
		abs, err := filepath.Abs(expandUser(o.out))
		if err != nil {
			return fail("Cannot use the output path %s: %v", o.out, err)
		}
		out = abs
	}
	useGH, keepHistory := !o.noPR, !o.noHistory
	var repo string
	if o.demo {
		tmp, err := os.MkdirTemp("", "campus-tracker-demo-")
		if err != nil {
			return fail("Could not make a temporary folder: %v", err)
		}
		defer os.RemoveAll(tmp)
		repo = filepath.Join(tmp, "trainee-26-demo")
		if _, err := lookPath("git"); err != nil {
			return fail("Git is not installed or not on your PATH. Install it from https://git-scm.com/downloads, then try again.")
		}
		if err := MakeDemoRepo(repo); err != nil {
			return fail("Could not build the demo repo: %v", err)
		}
		useGH, keepHistory = false, false
	} else {
		abs, err := filepath.Abs(expandUser(o.repo))
		if err != nil {
			return fail("Cannot use the repo path %s: %v", o.repo, err)
		}
		repo = abs
	}

	if o.doctor {
		Doctor(repo, stdout)
		return 0
	}
	if _, err := lookPath("git"); err != nil {
		return fail("Git is not installed or not on your PATH. Install it from https://git-scm.com/downloads, " +
			"then try again. (`campus-tracker --doctor` checks everything.)")
	}
	if _, err := os.Stat(filepath.Join(repo, "submissions")); err != nil {
		return fail("No 'submissions' folder in %s. Run this inside your training repo, or pass its path.", repo)
	}

	results := make([]Result, len(Modules))
	for i, m := range Modules {
		results[i] = CheckModule(repo, m.Folder)
	}
	pr, id := PullRequest(repo, useGH), RepoIdentity(repo, useGH)
	if err := os.MkdirAll(filepath.Dir(out), 0o755); err != nil {
		return fail("Cannot create the output folder %s: %v", filepath.Dir(out), err)
	}
	var hist []HistoryEntry
	if keepHistory {
		hist, _ = UpdateHistory(filepath.Dir(out), id.Name, Summarize(results))
	}
	page := Render(results, pr, GitSummary(repo), id, hist, today())
	if err := os.WriteFile(out, []byte(page), 0o644); err != nil {
		return fail("Cannot write %s: %v", out, err)
	}

	fmt.Fprintf(stdout, "Wrote %s\n", out)
	for i, m := range Modules {
		fmt.Fprintf(stdout, "  %-12s %s: %s\n", results[i].Status, m.Title, results[i].Note)
	}
	if !pr.Known && useGH {
		fmt.Fprintln(stdout, strings.TrimRight("Note: "+pr.Text+" "+pr.Hint, " "))
	}
	if o.export != "" {
		path := expandUser(o.export)
		raw, err := json.MarshalIndent(BuildExport(results, pr, id), "", "  ")
		if err != nil {
			return fail("Could not build the summary: %v", err)
		}
		if err := os.WriteFile(path, append(raw, '\n'), 0o644); err != nil {
			return fail("Cannot write %s: %v", path, err)
		}
		fmt.Fprintf(stdout, "Wrote %s (statuses only, safe to share if you choose to)\n", path)
	}
	return 0
}
