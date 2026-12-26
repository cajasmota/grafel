package main

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/service/kinesis"
	"github.com/aws/aws-lambda-go/lambda"
)

func newClient(local bool) (*kinesis.Kinesis, string, string) {
	k := new(kinesis.Kinesis)
	var stream string
	if local {
		stream = "local-events"
	} else {
		stream = "event-stream"
	}
	region := "us-east-1"
	return k, stream, region
}

func handle(ctx context.Context) {
	k, stream, _ := newClient(false)
	k.PutRecordsWithContext(ctx, &kinesis.PutRecordsInput{StreamName: &stream})
}

func main() {
	lambda.Start(handle)
}
