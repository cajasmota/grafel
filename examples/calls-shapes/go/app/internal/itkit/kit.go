package itkit

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"

	"example.com/app/internal/data"
)

// s8: only tests import this folder, so it is test code although its name does not say so.
func Seed(ctx context.Context, db *dynamodb.Client) {
	db.PutItem(ctx, &dynamodb.PutItemInput{TableName: aws.String("companies-it")})
	// n8: no link, a value of a test helper does not reach the code it tests.
	data.Drop(ctx, "companies-it")
}
