package main

import (
	"context"
	"os"

	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
)

func handle(ctx context.Context) error {
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return err
	}
	db := dynamodb.NewFromConfig(cfg)
	stock := aws.String(os.Getenv("STOCK_TABLE"))
	levels, err := db.Scan(ctx, &dynamodb.ScanInput{TableName: stock})
	if err != nil {
		return err
	}
	for _, level := range levels.Items {
		found, err := db.GetItem(ctx, &dynamodb.GetItemInput{
			TableName: aws.String(os.Getenv("CATALOG_TABLE")),
			Key:       level,
		})
		if err != nil {
			return err
		}
		if found.Item == nil {
			continue
		}
		if _, err := db.PutItem(ctx, &dynamodb.PutItemInput{TableName: stock, Item: level}); err != nil {
			return err
		}
	}
	return nil
}

func main() { lambda.Start(handle) }
