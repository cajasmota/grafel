package main

import (
	"net/http"
	"os"
)

func requestFacilities() {
	base := os.Getenv("TOOL_URL")
	http.Get(base + "/facilities")
}
