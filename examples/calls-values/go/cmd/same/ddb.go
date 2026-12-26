package main

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-lambda-go/lambda"
)

func handle(ctx context.Context, ddb *dynamodb.Client) {
	ddb.GetItem(ctx, &dynamodb.GetItemInput{TableName: aws.String(ClosedMonthsTable)})
}

func main() {
	lambda.Start(handle)
}
