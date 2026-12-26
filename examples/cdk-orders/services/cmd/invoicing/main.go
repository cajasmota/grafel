package main

import (
	"context"
	"os"
	"strings"

	"example.com/kettle/services/internal/store"
	"github.com/aws/aws-lambda-go/events"
	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/s3"
)

func handle(ctx context.Context, batch events.SQSEvent) error {
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return err
	}
	orders, files := store.New(cfg), s3.NewFromConfig(cfg)
	for _, msg := range batch.Records {
		if _, err := orders.Get(ctx, msg.Body); err != nil {
			return err
		}
		if _, err := files.PutObject(ctx, &s3.PutObjectInput{
			Bucket: aws.String(os.Getenv("INVOICE_BUCKET")),
			Key:    aws.String("invoices/" + msg.MessageId),
			Body:   strings.NewReader(msg.Body),
		}); err != nil {
			return err
		}
	}
	return nil
}

func main() { lambda.Start(handle) }
