package main

import (
	"context"
	"os"

	"github.com/aws/aws-lambda-go/lambda"

	"example.com/lib/repo"
)

func handle(ctx context.Context) {
	repo.NewCompanyRepository(nil, os.Getenv("TABLE_NAME")).Save(ctx)
}

func main() { lambda.Start(handle) }
