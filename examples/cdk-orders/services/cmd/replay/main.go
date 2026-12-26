package main

import (
	"context"
	"os"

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
	queue := sqs.NewFromConfig(cfg)
	for _, msg := range batch.Records {
		if _, err := queue.SendMessage(ctx, &sqs.SendMessageInput{
			QueueUrl:    aws.String(os.Getenv("TARGET_QUEUE_URL")),
			MessageBody: aws.String(msg.Body),
		}); err != nil {
			return err
		}
	}
	return nil
}

func main() { lambda.Start(handle) }
