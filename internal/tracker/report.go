package tracker

import (
	"math"
	"time"
)

// Summary counts the exercises by status.
type Summary struct {
	Ready      int `json:"ready"`
	Draft      int `json:"draft"`
	NotStarted int `json:"not_started"`
	Percent    int `json:"percent"`
}

// Summarize counts the results.
func Summarize(results []Result) Summary {
	var s Summary
	for _, r := range results {
		switch r.Status {
		case StatusReady:
			s.Ready++
		case StatusDraft:
			s.Draft++
		}
	}
	total := len(results)
	s.NotStarted = total - s.Ready - s.Draft
	if total > 0 {
		s.Percent = int(math.RoundToEven(100 * float64(s.Ready) / float64(total)))
	}
	return s
}

type exportModule struct {
	ID     string `json:"id"`
	Title  string `json:"title"`
	Status string `json:"status"`
	Words  *int   `json:"words"`
}

// Export is the small summary that is safe to share: statuses and counts only,
// never your answers.
type Export struct {
	Schema      string `json:"schema"`
	ToolVersion string `json:"tool_version"`
	Generated   string `json:"generated"`
	Trainee     struct {
		Repo  string `json:"repo"`
		Owner string `json:"owner"`
	} `json:"trainee"`
	Summary     Summary        `json:"summary"`
	Modules     []exportModule `json:"modules"`
	PullRequest struct {
		State string `json:"state"`
		Text  string `json:"text"`
	} `json:"pull_request"`
}

// BuildExport makes the shareable summary.
func BuildExport(results []Result, pr PR, id Identity) Export {
	e := Export{
		Schema:      Schema,
		ToolVersion: Version,
		Generated:   time.Now().UTC().Format("2006-01-02T15:04:05-07:00"),
		Summary:     Summarize(results),
	}
	e.Trainee.Repo, e.Trainee.Owner = id.Name, id.Owner
	for i, m := range Modules {
		e.Modules = append(e.Modules, exportModule{m.Folder, m.Title, results[i].Status, results[i].Words})
	}
	e.PullRequest.State, e.PullRequest.Text = pr.State, pr.Text
	return e
}
