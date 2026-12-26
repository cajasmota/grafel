package main

import (
	"context"

	"example.com/values/mecshared"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-lambda-go/lambda"
)

func handle(ctx context.Context) {
	var client *dynamodb.Client
	client.GetItem(ctx, &dynamodb.GetItemInput{TableName: aws.String(mecshared.ClosedMonthsTable)})
}

func main() {
	lambda.Start(handle)
}
