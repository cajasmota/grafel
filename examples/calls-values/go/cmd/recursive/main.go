package main

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-lambda-go/lambda"
)

func batchItems(ctx context.Context, client *dynamodb.Client) {
	var items []*dynamodb.BatchWriteItemInput
	item := &dynamodb.BatchWriteItemInput{RequestItems: map[string][]*dynamodb.WriteRequest{"RecursiveTable": {}}}
	items = append(items, item)
	client.BatchWriteItem(ctx, items)
}

func handle(ctx context.Context) {
	var client *dynamodb.Client
	batchItems(ctx, client)
}

func main() {
	lambda.Start(handle)
}
