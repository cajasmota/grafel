package main

import (
	"context"

	"example.com/values/data"
	"github.com/aws/aws-lambda-go/lambda"
)

func handle(ctx context.Context) {
	dao := data.UsersDao{Client: nil, TableName: "QAQueue"}
	data.Read(ctx, dao)
	data.Write(ctx, dao)
}

func main() {
	lambda.Start(handle)
}
