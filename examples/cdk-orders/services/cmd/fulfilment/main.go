package main

import (
	"context"
	"os"

	"example.com/kettle/services/internal/store"
	"github.com/aws/aws-lambda-go/events"
	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
)

func handle(ctx context.Context, batch events.SQSEvent) error {
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return err
	}
	orders, partner := store.New(cfg), sqs.NewFromConfig(cfg)
	for _, msg := range batch.Records {
		if _, err := orders.Get(ctx, msg.Body); err != nil {
			return err
		}
		if _, err := partner.SendMessage(ctx, &sqs.SendMessageInput{
			QueueUrl:    aws.String(os.Getenv("PARTNER_QUEUE_URL")),
			MessageBody: aws.String(msg.Body),
		}); err != nil {
			return err
		}
		if err := orders.SetStatus(ctx, msg.Body, "packing"); err != nil {
			return err
		}
	}
	return nil
}

func main() { lambda.Start(handle) }
