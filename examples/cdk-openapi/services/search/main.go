package main

import "github.com/aws/aws-lambda-go/lambda"

func handler() {}

func main() {
	lambda.Start(handler)
}
