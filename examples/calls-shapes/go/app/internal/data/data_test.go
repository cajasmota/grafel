package data

import (
	"testing"

	"example.com/app/internal/itkit"
)

func TestSeed(t *testing.T) { itkit.Seed(nil, nil) }

func TestPurge(t *testing.T) {
	Purge(nil, "test-table")
}

func TestExport(t *testing.T) {
	_ = OutputModel{BucketName: "bucket"}
}
