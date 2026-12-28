package main

import (
	"context"
	"os"

	"github.com/aws/aws-lambda-go/lambda"

	data "example.com/opensearch/src"
)

func Handler(ctx context.Context) error {
	dao := data.Dao{Domain: os.Getenv("D"), Index: os.Getenv("OPENSEARCH_INDEX")}
	dao.Save("id", "b")
	return nil
}

func main() {
	lambda.Start(Handler)
}
