package main

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-lambda-go/lambda"
)

type CtorRepo struct {
	cfg Cfg
}

type Cfg struct {
	Client    *dynamodb.Client
	TableName string
}

func NewCtorRepo(cfg Cfg) *CtorRepo {
	return &CtorRepo{cfg: cfg}
}

func (r *CtorRepo) Find(ctx context.Context) {
	input := &dynamodb.GetItemInput{TableName: aws.String(r.cfg.TableName)}
	r.cfg.Client.GetItemWithContext(ctx, input)
}

func handle(ctx context.Context) {
	r := NewCtorRepo(Cfg{Client: nil, TableName: "CtorTable"})
	r.Find(ctx)
}

func main() {
	lambda.Start(handle)
}
