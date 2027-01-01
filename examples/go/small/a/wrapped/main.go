package main

import (
	"example.com/app/util"
	"github.com/aws/aws-lambda-go/ddlambda"
	"github.com/aws/aws-lambda-go/lambda"
	"github.com/acme/wrap"
)

var (
	Handler = Search(Process)
	Alias   = util.Handler
	Empty   func()
	Late    = Search(Process)
	Start   = newDate("2020-01-01")
)

func init() {
	Late = Search(Other)
}

func Search(next func()) func() {
	return func() {
		find()
		next()
	}
}

func Process() {}

func Other() {}

func find() {}

func main() {
	lambda.Start(ddlambda.WrapFunction(Handler, util.Config()))
}

func viaAlias() {
	lambda.Start(Alias)
}

func viaEmpty() {
	lambda.Start(Empty)
}

func viaLate() {
	lambda.Start(Late)
}

func viaLibrary() {
	wrap.Do(Process)
}

func newDate(s string) string { return s }

// Start holds a date: newDate is not handed over.
func viaData() {
	wrap.Do(Start)
}
