package tracker

import (
	"fmt"
	"os"
	"path/filepath"
	"regexp"
	"sort"
	"strings"
	"time"
	"unicode"
)

var (
	reComment   = regexp.MustCompile(`(?s)<!--.*?-->`)
	reIntro     = regexp.MustCompile(`(?m)^##? Introduction to this exercise`)
	reH1        = regexp.MustCompile(`(?m)^# `)
	reSubmit    = regexp.MustCompile(`(?ms)^# Submitting the exercise.*\z`)
	reWord      = regexp.MustCompile(`[\p{L}\p{N}_]+`)
	imageSuffix = map[string]bool{".png": true, ".jpg": true, ".jpeg": true}
)

// Result is the status of one exercise.
type Result struct {
	Status string
	Note   string
	Words  *int // nil for the quiz, which has no word count
}

// removeIntro deletes each "Introduction to this exercise" section, up to the
// next top-level heading.
func removeIntro(text string) string {
	for {
		loc := reIntro.FindStringIndex(text)
		if loc == nil {
			return text
		}
		end := -1
		for _, h := range reH1.FindAllStringIndex(text, -1) {
			if h[0] >= loc[1] {
				end = h[0]
				break
			}
		}
		if end < 0 {
			return text
		}
		text = text[:loc[0]] + text[end:]
	}
}

// WrittenWords counts the words you wrote: template comments, the intro and
// the submit section are removed, and so are heading lines.
func WrittenWords(text string) int {
	text = reComment.ReplaceAllString(text, "")
	text = removeIntro(text)
	text = reSubmit.ReplaceAllString(text, "")
	var kept []string
	for _, ln := range strings.Split(text, "\n") {
		if !strings.HasPrefix(strings.TrimLeftFunc(ln, unicode.IsSpace), "#") {
			kept = append(kept, ln)
		}
	}
	return len(reWord.FindAllString(strings.Join(kept, " "), -1))
}

// Leftovers lists parts of the template that should be deleted before submitting.
func Leftovers(text string) []string {
	var left []string
	if n := strings.Count(text, "<!--"); n > 0 {
		left = append(left, fmt.Sprintf("%d template comment(s) still in the file", n))
	}
	if strings.Contains(text, "Introduction to this exercise") {
		left = append(left, "intro section at the top not deleted")
	}
	if strings.Contains(text, "# Submitting the exercise") {
		left = append(left, "'Submitting the exercise' section not deleted")
	}
	return left
}

// originalText returns the file as it was in the repo's first commit (the
// untouched template), or "" if that cannot be found.
func originalText(repo, path string) string {
	roots, err := runCmd(repo, 10*time.Second, "git", "rev-list", "--max-parents=0", "HEAD")
	if err != nil {
		return ""
	}
	fields := strings.Fields(roots.Stdout)
	if len(fields) == 0 {
		return ""
	}
	rel, err := filepath.Rel(repo, path)
	if err != nil {
		return ""
	}
	show, err := runCmd(repo, 10*time.Second, "git", "show", fields[0]+":"+filepath.ToSlash(rel))
	if err != nil {
		return ""
	}
	return show.Stdout
}

func sortedGlob(dir, pattern string) []string {
	matches, _ := filepath.Glob(filepath.Join(dir, pattern))
	sort.Strings(matches)
	return matches
}

// CheckModule decides the status of one exercise from the files in the repo.
// It only reads.
func CheckModule(repo, folder string) Result {
	dir := filepath.Join(repo, "submissions", folder)
	if folder == QuizFolder {
		entries, _ := os.ReadDir(dir)
		for _, e := range entries {
			name := strings.ToLower(e.Name())
			if strings.HasPrefix(name, "results.") && imageSuffix[filepath.Ext(name)] {
				return Result{Status: StatusReady, Note: e.Name() + " found. Check the score is 90% or more."}
			}
		}
		return Result{Status: StatusNotStarted, Note: "No results.png/.jpg in the folder yet."}
	}
	files := sortedGlob(dir, "*.md")
	if len(files) == 0 {
		return Result{Status: StatusNotStarted, Note: "File not found."}
	}
	raw, err := os.ReadFile(files[0])
	if err != nil {
		return Result{Status: StatusNotStarted, Note: "File could not be read."}
	}
	text := string(raw)
	orig := originalText(repo, files[0])
	words := WrittenWords(text) - WrittenWords(orig)
	if words < 0 {
		words = 0
	}
	left := Leftovers(text)
	switch {
	case strings.TrimSpace(text) == strings.TrimSpace(orig) || words < StartedWords:
		return Result{StatusNotStarted, "Still the empty template.", &words}
	case len(left) > 0:
		return Result{StatusDraft, strings.Join(left, "; "), &words}
	case words < MinWords:
		return Result{StatusDraft, fmt.Sprintf("Only %d words, probably too thin.", words), &words}
	}
	return Result{StatusReady, fmt.Sprintf("%d words written, template cleaned up.", words), &words}
}
