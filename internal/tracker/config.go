// Package tracker holds everything the campus-tracker command does.
// It uses only the Go standard library, on purpose.
package tracker

// Version is the tracker version. Keep it in step with CHANGELOG.md.
const Version = "0.4.0"

const (
	// Schema is the version of the shareable summary file.
	Schema = "campus-expert-tracker/v1"
	// MinWords: below this, a finished-looking file is probably too thin.
	MinWords = 150
	// StartedWords: below this, the file still counts as not started.
	StartedWords = 30
	// QuizFolder is the module that is a screenshot, not a written file.
	QuizFolder = "05-git-quiz"
)

// The three states an exercise can be in.
const (
	StatusReady      = "Ready"
	StatusDraft      = "Draft"
	StatusNotStarted = "Not started"
)

// Module is one training exercise.
type Module struct {
	Folder      string
	Title       string
	Description string
}

// Modules matches the 2026 training template. If the template changes, edit
// this list (and MODS in docs/admin.html, which has the same list).
var Modules = []Module{
	{"01-introduction", "Introduction", "Community assessment"},
	{"02-inclusive-communities", "Inclusive Communities", "Inclusion analysis"},
	{"03-information-design", "Information Design", "Workshop design"},
	{"04-public-speaking", "Public Speaking", "Talk proposal (slides and recording come after approval)"},
	{"05-git-quiz", "Git Quiz", "Quiz, 90% or more, screenshot named results"},
	{"06-community-impact", "Community Impact", "Impact proposal"},
}
