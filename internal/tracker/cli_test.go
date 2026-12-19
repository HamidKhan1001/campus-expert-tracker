package tracker

import (
	"bytes"
	"encoding/json"
	"os"
	"path/filepath"
	"strings"
	"testing"
)

func run(t *testing.T, args ...string) (code int, stdout, stderr string) {
	t.Helper()
	var so, se bytes.Buffer
	code = Run(args, &so, &se)
	return code, so.String(), se.String()
}

func runDemo(t *testing.T) (summary Export, rawJSON, page string) {
	t.Helper()
	dir := t.TempDir()
	out, exp := filepath.Join(dir, "out.html"), filepath.Join(dir, "summary.json")
	if code, _, stderr := run(t, "--demo", "-o", out, "--export", exp); code != 0 {
		t.Fatalf("exit %d: %s", code, stderr)
	}
	raw, err := os.ReadFile(exp)
	if err != nil {
		t.Fatal(err)
	}
	if err := json.Unmarshal(raw, &summary); err != nil {
		t.Fatal(err)
	}
	pageRaw, err := os.ReadFile(out)
	if err != nil {
		t.Fatal(err)
	}
	return summary, string(raw), string(pageRaw)
}

func TestDemoSummaryCountsAddUp(t *testing.T) {
	s, _, _ := runDemo(t)
	c := s.Summary
	if c.Ready+c.Draft+c.NotStarted != len(Modules) {
		t.Errorf("counts do not add up: %+v", c)
	}
	if c.Percent != 17 {
		t.Errorf("1 of 6 ready should be 17%%, got %d", c.Percent)
	}
}

func TestExportHasSchemaAndNoAnswers(t *testing.T) {
	s, raw, _ := runDemo(t)
	if s.Schema != Schema || s.ToolVersion != Version {
		t.Errorf("schema %q version %q", s.Schema, s.ToolVersion)
	}
	if strings.Contains(raw, "sample") || strings.Contains(raw, "draft draft") {
		t.Error("the export must never contain what was written")
	}
	if len(s.Modules) != len(Modules) {
		t.Fatalf("got %d modules", len(s.Modules))
	}
	for i, m := range Modules {
		if s.Modules[i].ID != m.Folder {
			t.Errorf("module %d is %s, want %s", i, s.Modules[i].ID, m.Folder)
		}
	}
}

func TestHTMLIsWritten(t *testing.T) {
	_, _, page := runDemo(t)
	contains(t, page, "Overall progress")
	contains(t, page, "trainee-26-demo")
}

func TestPageIsNotWrittenIntoTheRepo(t *testing.T) {
	t.Setenv("CAMPUS_TRACKER_HOME", "")
	if filepath.Base(DefaultOutDir()) != ".campus-tracker" {
		t.Errorf("got %s", DefaultOutDir())
	}
	t.Setenv("CAMPUS_TRACKER_HOME", "/somewhere")
	if DefaultOutDir() != "/somewhere" {
		t.Errorf("home override ignored: %s", DefaultOutDir())
	}
}

func TestWholeRunSurvivesWithoutGh(t *testing.T) {
	onlyGhMissing(t)
	out := filepath.Join(t.TempDir(), "o.html")
	if code, _, stderr := run(t, demoRepo(t), "-o", out, "--no-history"); code != 0 {
		t.Fatalf("exit %d: %s", code, stderr)
	}
	raw, err := os.ReadFile(out)
	if err != nil {
		t.Fatal(err)
	}
	contains(t, string(raw), "not installed")
	contains(t, string(raw), "Overall progress")
}

func TestNotATrainingRepoGivesAClearMessage(t *testing.T) {
	code, _, stderr := run(t, t.TempDir())
	if code == 0 {
		t.Error("should fail")
	}
	contains(t, stderr, "submissions")
}

func TestOptionsCanComeBeforeOrAfterTheRepo(t *testing.T) {
	o, err := parseArgs([]string{"--no-pr", "some/repo", "-o", "x.html", "--export=y.json"})
	if err != nil || o.repo != "some/repo" || o.out != "x.html" || o.export != "y.json" || !o.noPR {
		t.Errorf("got %+v, %v", o, err)
	}
	if _, err := parseArgs([]string{"--nope"}); err == nil {
		t.Error("unknown option should fail")
	}
	if _, err := parseArgs([]string{"a", "b"}); err == nil {
		t.Error("two repos should fail")
	}
	if _, err := parseArgs([]string{"-o"}); err == nil {
		t.Error("missing value should fail")
	}
}

func TestVersionAndHelp(t *testing.T) {
	_, out, _ := run(t, "--version")
	contains(t, out, Version)
	_, out, _ = run(t, "--help")
	contains(t, out, "usage: campus-tracker")
}

func TestHistoryKeepsOneSnapshotPerDay(t *testing.T) {
	dir := t.TempDir()
	s := Summarize([]Result{{Status: StatusReady}, {Status: StatusDraft}})
	if _, err := UpdateHistory(dir, "r", s); err != nil {
		t.Fatal(err)
	}
	hist, err := UpdateHistory(dir, "r", s)
	if err != nil || len(hist) != 1 {
		t.Errorf("got %d snapshots, %v", len(hist), err)
	}
}

func TestBadHistoryFileIsIgnored(t *testing.T) {
	dir := t.TempDir()
	if err := os.WriteFile(filepath.Join(dir, "tracker-history-r.json"), []byte("not json"), 0o644); err != nil {
		t.Fatal(err)
	}
	hist, _ := UpdateHistory(dir, "r", Summarize([]Result{{Status: StatusReady}}))
	if len(hist) != 1 {
		t.Errorf("got %d snapshots", len(hist))
	}
}
