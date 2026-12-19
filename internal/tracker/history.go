package tracker

import (
	"encoding/json"
	"os"
	"path/filepath"
	"time"
)

// HistoryEntry is one day's snapshot.
type HistoryEntry struct {
	Date       string `json:"date"`
	Ready      int    `json:"ready"`
	Draft      int    `json:"draft"`
	NotStarted int    `json:"not_started"`
	Percent    int    `json:"percent"`
}

var today = func() string { return time.Now().Format("2006-01-02") }

// UpdateHistory keeps one snapshot per day, the last 60 days.
func UpdateHistory(outDir, name string, s Summary) ([]HistoryEntry, error) {
	p := filepath.Join(outDir, "tracker-history-"+name+".json")
	var hist []HistoryEntry
	if raw, err := os.ReadFile(p); err == nil {
		if json.Unmarshal(raw, &hist) != nil {
			hist = nil
		}
	}
	d := today()
	kept := hist[:0:0]
	for _, h := range hist {
		if h.Date != d {
			kept = append(kept, h)
		}
	}
	kept = append(kept, HistoryEntry{d, s.Ready, s.Draft, s.NotStarted, s.Percent})
	if len(kept) > 60 {
		kept = kept[len(kept)-60:]
	}
	raw, err := json.MarshalIndent(kept, "", " ")
	if err != nil {
		return kept, err
	}
	return kept, os.WriteFile(p, raw, 0o644)
}
