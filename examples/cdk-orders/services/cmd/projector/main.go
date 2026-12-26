package main

import (
	"context"
	"encoding/json"
	"os"

	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

// The function has two sources (table stream and bus rule), so it takes raw JSON.
func handle(ctx context.Context, event json.RawMessage) error {
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return err
	}
	_, err = dynamodb.NewFromConfig(cfg).UpdateItem(ctx, &dynamodb.UpdateItemInput{
		TableName:        aws.String(os.Getenv("STOCK_TABLE")),
		Key:              map[string]types.AttributeValue{"sku": &types.AttributeValueMemberS{Value: "events-seen"}},
		UpdateExpression: aws.String("ADD seen :n"),
		ExpressionAttributeValues: map[string]types.AttributeValue{
			":n": &types.AttributeValueMemberN{Value: "1"},
		},
	})
	return err
}

func main() { lambda.Start(handle) }
