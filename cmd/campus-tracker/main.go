// Command campus-tracker is a local, read-only progress tracker for the
// GitHub Campus Expert training.
package main

import (
	"os"

	"github.com/HamidKhan1001/campus-expert-tracker/internal/tracker"
)

func main() {
	os.Exit(tracker.Run(os.Args[1:], os.Stdout, os.Stderr))
}
