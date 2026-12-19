.PHONY: build test demo doctor fmt clean

build:
	go build -o campus-tracker ./cmd/campus-tracker

test:
	go vet ./...
	go test ./...

demo:
	go run ./cmd/campus-tracker --demo

doctor:
	go run ./cmd/campus-tracker --doctor

fmt:
	gofmt -w .

clean:
	rm -f campus-tracker campus-tracker.exe
