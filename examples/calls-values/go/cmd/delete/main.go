package main

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-lambda-go/lambda"
)

type Item struct{}

func deleteAll(ctx context.Context, table string, items []Item) {
	var client *dynamodb.Client
	reqs := map[string][]*dynamodb.WriteRequest{}
	client.BatchWriteItem(ctx, &dynamodb.BatchWriteItemInput{RequestItems: map[string][]*dynamodb.WriteRequest{table: reqs}})
}

func handle(ctx context.Context) {
	var chunk []Item
	go deleteAll(ctx, "Fax", chunk)
}

func main() {
	lambda.Start(handle)
}
