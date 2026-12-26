package main

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-lambda-go/lambda"
)

const MapConstTable = "MapConstTable"

func batchGetInline(ctx context.Context, client *dynamodb.Client) {
	client.BatchGetItem(ctx, &dynamodb.BatchGetItemInput{RequestItems: map[string]*dynamodb.KeysAndAttributes{"Corrections": {Keys: nil}}})
}

func batchGetParam(ctx context.Context, client *dynamodb.Client, table string) {
	client.BatchGetItem(ctx, &dynamodb.BatchGetItemInput{RequestItems: map[string]*dynamodb.KeysAndAttributes{table: {Keys: nil}}})
}

func batchWriteConst(ctx context.Context, client *dynamodb.Client, rows []*dynamodb.WriteRequest) {
	client.BatchWriteItem(ctx, &dynamodb.BatchWriteItemInput{RequestItems: map[string][]*dynamodb.WriteRequest{MapConstTable: rows}})
}

func batchWriteParam(ctx context.Context, client *dynamodb.Client, table string, rows []*dynamodb.WriteRequest) {
	client.BatchWriteItem(ctx, &dynamodb.BatchWriteItemInput{RequestItems: map[string][]*dynamodb.WriteRequest{table: rows}})
}

func handle(ctx context.Context) {
	var client *dynamodb.Client
	var rows []*dynamodb.WriteRequest
	batchGetInline(ctx, client)
	batchGetParam(ctx, client, "ParamTable")
	batchWriteConst(ctx, client, rows)
	batchWriteParam(ctx, client, "WriteParamTable", rows)
}

func main() {
	lambda.Start(handle)
}
