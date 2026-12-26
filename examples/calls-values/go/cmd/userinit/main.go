package main

import (
	"context"

	"example.com/values/data"
	"github.com/aws/aws-lambda-go/lambda"
)

var users *data.UsersDao

func init() {
	users = &data.UsersDao{Client: nil, TableName: "QAQueue"}
}

func handle(ctx context.Context) {
	users.FindUser(ctx)
	users.UpdateUser(ctx)
}

func main() {
	lambda.Start(handle)
}
