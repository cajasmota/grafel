package main

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-lambda-go/lambda"
)

func lateVar(ctx context.Context, client *dynamodb.Client) {
	var table string
	client.GetItem(ctx, &dynamodb.GetItemInput{TableName: aws.String(table)})
	table = "LateGo"
}

func lateField(ctx context.Context, client *dynamodb.Client) {
	input := &dynamodb.GetItemInput{}
	client.GetItem(ctx, input)
	input.TableName = aws.String("LateField")
}

func loopField(ctx context.Context, client *dynamodb.Client) {
	input := &dynamodb.GetItemInput{}
	for range []string{"LoopGo"} {
		client.GetItem(ctx, input)
		input.TableName = aws.String("LoopGo")
	}
}

func loopThree(ctx context.Context, client *dynamodb.Client) {
	input := &dynamodb.GetItemInput{}
	for i := 0; i < 3; i++ {
		client.GetItem(ctx, input)
		input.TableName = aws.String("LoopThreeGo")
	}
}

func loopCond(ctx context.Context, client *dynamodb.Client, ok bool) {
	input := &dynamodb.GetItemInput{}
	for ok {
		client.GetItem(ctx, input)
		input.TableName = aws.String("LoopCondGo")
	}
}

func handle(ctx context.Context) {
	var client *dynamodb.Client
	lateVar(ctx, client)
	lateField(ctx, client)
	loopField(ctx, client)
}

func main() {
	lambda.Start(handle)
}

func lateSwitch(ctx context.Context, client *dynamodb.Client, mode int) {
	input := &dynamodb.GetItemInput{}
	switch mode {
	case 1:
		client.GetItem(ctx, input)
		input.TableName = aws.String("LateSwitch")
	}
}

func lateSelect(ctx context.Context, client *dynamodb.Client) {
	input := &dynamodb.GetItemInput{}
	select {
	default:
		client.GetItem(ctx, input)
		input.TableName = aws.String("LateSelect")
	}
}

func lateIf(ctx context.Context, client *dynamodb.Client, ok bool) {
	input := &dynamodb.GetItemInput{}
	if ok {
		client.GetItem(ctx, input)
		input.TableName = aws.String("LateIf")
	}
}

func loopForever(ctx context.Context, client *dynamodb.Client) {
	input := &dynamodb.GetItemInput{}
	for {
		client.GetItem(ctx, input)
		input.TableName = aws.String("ForeverGo")
	}
}
