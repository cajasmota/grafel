package main

import (
	"context"
	"fmt"
	"os"
	"strings"

	"example.com/kettle/services/internal/store"
	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/s3"
)

func handle(ctx context.Context) error {
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return err
	}
	count, err := store.New(cfg).Count(ctx)
	if err != nil {
		return err
	}
	_, err = s3.NewFromConfig(cfg).PutObject(ctx, &s3.PutObjectInput{
		Bucket: aws.String(os.Getenv("REPORTS_BUCKET")),
		Key:    aws.String(os.Getenv("REPORT_PERIOD") + ".txt"),
		Body:   strings.NewReader(fmt.Sprintf("orders: %d\n", count)),
	})
	return err
}

func main() { lambda.Start(handle) }
