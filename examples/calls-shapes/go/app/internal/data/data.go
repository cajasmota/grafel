package data

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/s3"
)

var TableName string

var Other string

var db *dynamodb.Client

// s5: a variable of the package, set by the caller.
func Query(ctx context.Context) {
	db.Query(ctx, &dynamodb.QueryInput{TableName: aws.String(TableName)})
}

// n1: no link, the only value is computed.
func Lookup(ctx context.Context) {
	db.Query(ctx, &dynamodb.QueryInput{TableName: aws.String(Other)})
}

// n2: no link, only a test passes a text.
func Purge(ctx context.Context, name string) {
	db.DeleteItem(ctx, &dynamodb.DeleteItemInput{TableName: aws.String(name)})
}

type OutputModel struct{ BucketName string }

var files *s3.Client

// n7: no link, only a test ever puts a text in the field.
func Export(ctx context.Context, input OutputModel) {
	files.PutObject(ctx, &s3.PutObjectInput{Bucket: aws.String(input.BucketName)})
}

// n8: no link, only a helper of the tests passes a text.
func Drop(ctx context.Context, name string) {
	db.DeleteItem(ctx, &dynamodb.DeleteItemInput{TableName: aws.String(name)})
}
