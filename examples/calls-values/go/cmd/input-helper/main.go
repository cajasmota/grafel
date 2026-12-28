package main

import (
	"context"
	"os"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-lambda-go/lambda"
)

var TableName string

func init() {
	TableName = os.Getenv("TABLE")
}

type Dao struct {
	DB *dynamodb.Client
}

func (d Dao) Periods(ctx context.Context, pk string) error {
	input := periodInput(pk)
	_, err := d.DB.QueryWithContext(ctx, input)
	return err
}

func periodInput(pk string) *dynamodb.QueryInput {
	projection := "#start, #end"
	input := &dynamodb.QueryInput{TableName: aws.String(TableName), ProjectionExpression: &projection}
	return input
}

func (d Dao) Field(ctx context.Context) error {
	input := changedInput()
	_, err := d.DB.GetItemWithContext(ctx, input)
	return err
}

func changedInput() *dynamodb.GetItemInput {
	projection := "#start, #end"
	input := &dynamodb.GetItemInput{TableName: aws.String(TableName), ProjectionExpression: &projection}
	input.TableName = aws.String("ChangedTable")
	return input
}

func (d Dao) Two(ctx context.Context) error {
	input, err := twoInput()
	if err != nil {
		return err
	}
	_, err = d.DB.GetItemWithContext(ctx, input)
	return err
}

func twoInput() (*dynamodb.GetItemInput, error) {
	projection := "#start, #end"
	input := &dynamodb.GetItemInput{TableName: aws.String("TwoTable"), ProjectionExpression: &projection}
	return input, nil
}

func (d Dao) Branch(ctx context.Context, flag bool) error {
	input := branchInput(flag)
	_, err := d.DB.GetItemWithContext(ctx, input)
	return err
}

func branchInput(flag bool) *dynamodb.GetItemInput {
	if flag {
		input := &dynamodb.GetItemInput{TableName: aws.String("BranchA")}
		return input
	}
	input := &dynamodb.GetItemInput{TableName: aws.String("BranchB")}
	return input
}

func (d Dao) Recurse(ctx context.Context) error {
	input := recurseInput(1)
	_, err := d.DB.GetItemWithContext(ctx, input)
	return err
}

func recurseInput(n int) *dynamodb.GetItemInput {
	if n > 0 {
		return recurseInput(n - 1)
	}
	return &dynamodb.GetItemInput{TableName: aws.String("RecursiveTable")}
}

func (d Dao) Library(ctx context.Context) error {
	input := dynamodb.NewItemInput()
	_, err := d.DB.GetItemWithContext(ctx, input)
	return err
}

func handle(ctx context.Context) {
	var d Dao
	_ = d.Periods(ctx, "pk")
	_ = d.Field(ctx)
	_ = d.Two(ctx)
	_ = d.Branch(ctx, true)
	_ = d.Recurse(ctx)
	_ = d.Library(ctx)
}

func main() {
	lambda.Start(handle)
}
