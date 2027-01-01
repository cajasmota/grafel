package main

import (
	"context"
	"net/http"
	"strings"

	"example.com/app/util"
	"github.com/aws/aws-lambda-go/ddlambda"
	"github.com/aws/aws-lambda-go/lambda"
)

type Event struct{}

func save(e Event) error { return nil }

func Handler(ctx context.Context, e Event) error { return save(e) }

func main() {
	lambda.Start(ddlambda.WrapFunction(Handler, util.Config()))
}

type Server struct{}

func (s *Server) serve(w http.ResponseWriter, r *http.Request) {}

func register(s *Server) {
	http.HandleFunc("/x", s.serve)
}

type Step struct {
	Name string
	Run  func()
}

func runA() {}
func runB() {}

var steps = []Step{{Name: "a", Run: runA}}

func other() {
	lambda.Start(util.Handler)
}

func convert() {
	http.Handle("/y", http.HandlerFunc(servePlain))
}

func servePlain(w http.ResponseWriter, r *http.Request) {}

func shadow(Handler func()) {
	lambda.Start(Handler)
}

func localKnown() {
	h := Handler
	lambda.Start(h)
}

func localShadow() {
	Handler := func() {}
	lambda.Start(Handler)
}

func newHandler() func() {
	return func() {}
}

func immediate() {
	lambda.Start(newHandler())
}

func library() {
	lambda.Start(strings.TrimSpace)
}

func twice() {
	lambda.Start(Handler, Handler)
}

func localList() {
	localSteps := []Step{{Name: "b", Run: runB}}
	_ = localSteps
}
