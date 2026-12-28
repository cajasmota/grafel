package main

import (
	"context"
	"os"

	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go/service/dynamodb"
	"github.com/aws/aws-sdk-go/service/dynamodb/dynamodbiface"
	"github.com/aws/aws-sdk-go/service/sfn"
	"github.com/aws/aws-sdk-go/service/sfn/sfniface"
	"github.com/aws/aws-sdk-go/service/sqs"
	"github.com/aws/aws-sdk-go/service/sqs/sqsiface"
)

var arn string
var otherArn string
var queueURL string
var tableName string

func init() {
	arn = os.Getenv("STATE_MACHINE_ARN")
	otherArn = os.Getenv("OTHER_STATE_MACHINE_ARN")
	queueURL = os.Getenv("QUEUE_URL")
	tableName = os.Getenv("TABLE_NAME")
}

type IClient interface {
	Start(ctx context.Context, stateMachineArn string, body string) error
	StartSync(ctx context.Context, stateMachineArn string, body string) error
	StartContext(ctx context.Context, stateMachineArn string, body string) error
	Send(ctx context.Context, queueURL string, body string) error
	Put(ctx context.Context, tableName string) error
}

var client IClient

type Client struct {
	SFN sfniface.SFNAPI
	SQS sqsiface.SQSAPI
	DDB dynamodbiface.DynamoDBAPI
}

func (c *Client) Start(ctx context.Context, stateMachineArn string, body string) error {
	input := sfn.StartExecutionInput{Input: &body, StateMachineArn: &stateMachineArn}
	_, err := c.SFN.StartExecution(&input)
	return err
}

func (c *Client) StartSync(ctx context.Context, stateMachineArn string, body string) error {
	input := sfn.StartSyncExecutionInput{Input: &body, StateMachineArn: &stateMachineArn}
	req, out := c.SFN.StartSyncExecutionRequest(&input)
	req.SetContext(ctx)
	err := req.Send()
	_ = out
	return err
}

func (c *Client) StartContext(ctx context.Context, stateMachineArn string, body string) error {
	input := sfn.StartExecutionInput{Input: &body, StateMachineArn: &stateMachineArn}
	_, err := c.SFN.StartExecutionWithContext(ctx, &input)
	return err
}

func (c *Client) Send(ctx context.Context, queueURL string, body string) error {
	input := sqs.SendMessageInput{QueueUrl: &queueURL, MessageBody: &body}
	req, out := c.SQS.SendMessageRequest(&input)
	req.SetContext(ctx)
	err := req.Send()
	_ = out
	return err
}

func (c *Client) Put(ctx context.Context, tableName string) error {
	input := dynamodb.PutItemInput{TableName: &tableName}
	req, out := c.DDB.PutItemRequest(&input)
	req.SetContext(ctx)
	err := req.Send()
	_ = out
	return err
}

func Handler(ctx context.Context) error {
	return client.Start(ctx, arn, "x")
}

func HandlerSync(ctx context.Context) error {
	return client.StartSync(ctx, arn, "x")
}

func HandlerTwo(ctx context.Context) error {
	return client.Start(ctx, otherArn, "x")
}

func HandlerContext(ctx context.Context) error {
	return client.StartContext(ctx, arn, "x")
}

func SendHandler(ctx context.Context) error {
	return client.Send(ctx, queueURL, "x")
}

func PutHandler(ctx context.Context) error {
	return client.Put(ctx, tableName)
}

func BuildRequest(input *sfn.StartExecutionInput) *sfn.StartExecutionInput {
	return input
}

func RequestHandler(ctx context.Context) error {
	body := "x"
	input := sfn.StartExecutionInput{Input: &body, StateMachineArn: &arn}
	_ = BuildRequest(&input)
	return nil
}

func main() {
	lambda.Start(Handler)
}
