package tracker

import (
	"fmt"
	"html"
	"strings"
)

var statusClass = map[string]string{StatusReady: "ready", StatusDraft: "draft", StatusNotStarted: "not"}

// Render builds the whole progress page as one HTML string. It touches no
// files and no network.
func Render(results []Result, pr PR, gitLine string, id Identity, hist []HistoryEntry, date string) string {
	esc := html.EscapeString
	total := len(results)
	sum := Summarize(results)
	var segs, rows, tasks, histRows strings.Builder

	for _, r := range results {
		extra := ""
		if r.Status != StatusNotStarted {
			extra = statusClass[r.Status]
		}
		fmt.Fprintf(&segs, "<div class='seg %s'></div>", extra)
	}
	for i, m := range Modules {
		r := results[i]
		fmt.Fprintf(&rows,
			"<div class='row'>%s<div class='main'><div class='t'>%s</div><div class='d'>%s</div><div class='n'>%s</div></div><span class='lbl %s'>%s</span></div>",
			statusIcon[r.Status], esc(m.Title), esc(m.Description), esc(r.Note), statusClass[r.Status], r.Status)
		checked := ""
		if r.Status == StatusReady {
			checked = "checked"
		}
		fmt.Fprintf(&tasks, "<label class='task'><input type='checkbox' disabled %s> %s</label>", checked, esc(m.Title))
	}
	tasks.WriteString("<label class='task'><input type='checkbox' disabled> Module 7: request the review once all six are in the pull request</label>")

	last := hist
	if len(last) > 8 {
		last = last[len(last)-8:]
	}
	for i := len(last) - 1; i >= 0; i-- {
		h := last[i]
		fmt.Fprintf(&histRows,
			"<div class='row'><div class='main'><span class='t'>%s</span></div><span class='d'>%d ready, %d draft, %d not started (%d%%)</span></div>",
			esc(h.Date), h.Ready, h.Draft, h.NotStarted, h.Percent)
	}
	histBox := ""
	if histRows.Len() > 0 {
		histBox = "<div class='box'><h2>Progress over time</h2>" + histRows.String() + "</div>"
	}

	ownerHTML := ""
	if id.Owner != "" {
		ownerHTML = "<span>" + esc(id.Owner) + "</span><span class='sl'>/</span>"
	}
	visHTML := ""
	if id.Visibility != "" {
		visHTML = "<span class='pill'>" + esc(id.Visibility) + "</span>"
	}
	state := pr.State
	if state == "" {
		state = "none"
	}
	cls := map[string]string{"OPEN": "open", "MERGED": "merged", "CLOSED": "closed"}[state]
	if cls == "" {
		cls = "none"
	}
	link := ""
	if pr.URL != "" {
		link = " <a href='" + esc(pr.URL) + "'>View on GitHub</a>"
	}
	hint := ""
	if pr.Hint != "" {
		hint = "<div class='foot' style='margin-top:8px'>" + esc(pr.Hint) + "</div>"
	}

	var b strings.Builder
	b.WriteString("<!doctype html><html lang='en'><head><meta charset='utf-8'>")
	b.WriteString("<meta name='viewport' content='width=device-width,initial-scale=1'>")
	b.WriteString("<title>Campus Expert training tracker</title><style>" + pageCSS + "</style></head><body>")
	b.WriteString("<div class='top'>" + githubMark + "<b>Campus Expert</b><span>training tracker</span></div>")
	b.WriteString("<div class='wrap'>")
	fmt.Fprintf(&b, "<h1 class='repo'>%s<a>%s</a>%s</h1>", ownerHTML, esc(id.Name), visHTML)
	fmt.Fprintf(&b, "<p class='sub'>Generated %s from your local repo. Only you see this.</p>", date)
	b.WriteString("<div class='box'><h2>Overall progress</h2><div class='pad'>")
	fmt.Fprintf(&b, "<div class='bigpct'>%d%%</div><div class='segs'>%s</div>", sum.Percent, segs.String())
	fmt.Fprintf(&b, "<div class='stats'><span><i class='dot' style='background:var(--green)'></i>%d ready</span>", sum.Ready)
	fmt.Fprintf(&b, "<span><i class='dot' style='background:var(--attn)'></i>%d in draft</span>", sum.Draft)
	fmt.Fprintf(&b, "<span><i class='dot' style='background:var(--gray)'></i>%d not started</span></div></div></div>", total-sum.Ready-sum.Draft)
	b.WriteString("<div class='box'><h2>Exercises</h2>" + rows.String() + "</div>")
	b.WriteString("<div class='box'><h2>What is left</h2><div style='padding:8px 0'>" + tasks.String() + "</div></div>")
	b.WriteString("<div class='box'><h2>Pull request</h2><div class='pad'>")
	fmt.Fprintf(&b, "<span class='state %s'>%s</span>%s%s</div></div>", cls, esc(pr.Text), link, hint)
	b.WriteString(histBox)
	b.WriteString("<div class='box'><h2>Branch</h2><div class='pad'><code>" + esc(gitLine) + "</code></div></div>")
	b.WriteString("<p class='foot'>Status comes from simple checks (word count, leftover template parts), not from a reviewer. ")
	b.WriteString("Only the program manager decides what is approved.</p></div></body></html>")
	return b.String()
}
