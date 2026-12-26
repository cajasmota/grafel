package main

import (
	"context"
	"os"

	"example.com/values/repository"
	"github.com/aws/aws-lambda-go/lambda"
)

func handle(ctx context.Context) {
	tableName := os.Getenv("TABLE_NAME")
	repo := repository.NewFaxRepository(nil, tableName)
	repo.Find()
}

func main() {
	lambda.Start(handle)
}
