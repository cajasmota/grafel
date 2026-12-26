package main

import (
	"context"
	"os"

	"github.com/aws/aws-lambda-go/lambda"

	"example.com/shop/publisher"
)

func handle(ctx context.Context) error {
	publisher.New(nil, os.Getenv("QUEUE_URL")).Send(ctx, "b")
	return nil
}

func main() {
	lambda.Start(handle)
}
