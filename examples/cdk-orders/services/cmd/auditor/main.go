package main

import (
	"context"
	"os"

	"github.com/aws/aws-lambda-go/events"
	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

func handle(ctx context.Context, batch events.SQSEvent) error {
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return err
	}
	db := dynamodb.NewFromConfig(cfg)
	for _, msg := range batch.Records {
		if _, err := db.PutItem(ctx, &dynamodb.PutItemInput{
			TableName: aws.String(os.Getenv("AUDIT_TABLE")),
			Item: map[string]types.AttributeValue{
				"eventId": &types.AttributeValueMemberS{Value: msg.MessageId},
				"body":    &types.AttributeValueMemberS{Value: msg.Body},
			},
		}); err != nil {
			return err
		}
	}
	return nil
}

func main() { lambda.Start(handle) }
