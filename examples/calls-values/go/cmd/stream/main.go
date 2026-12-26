package main

import (
	"context"
	"os"

	"github.com/aws/aws-sdk-go-v2/service/kinesis"
	"github.com/aws/aws-lambda-go/lambda"
)

func newClient() (*kinesis.Kinesis, string, string) {
	k := new(kinesis.Kinesis)
	region := os.Getenv("REGION")
	return k, os.Getenv("STREAM"), region
}

func handle(ctx context.Context) {
	k, stream, _ := newClient()
	k.PutRecordsWithContext(ctx, &kinesis.PutRecordsInput{StreamName: &stream})
}

func main() {
	lambda.Start(handle)
}
