package main

import (
	"context"

	"example.com/values/data"
	"github.com/aws/aws-lambda-go/lambda"
)

var users *data.UsersDao

func handle(ctx context.Context) {
	users.FindUser(ctx)
}

func main() {
	users = &data.UsersDao{Client: nil, TableName: "QAQueue"}
	lambda.Start(handle)
}
