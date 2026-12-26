package main

import (
	"context"
	"errors"
	"os"

	"example.com/kettle/services/internal/store"
	"github.com/aws/aws-lambda-go/events"
	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/config"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
	"github.com/aws/aws-sdk-go-v2/service/eventbridge"
	ebtypes "github.com/aws/aws-sdk-go-v2/service/eventbridge/types"
	"github.com/aws/aws-sdk-go-v2/service/sns"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
)

func handle(ctx context.Context, req events.APIGatewayProxyRequest) (events.APIGatewayProxyResponse, error) {
	fail := events.APIGatewayProxyResponse{StatusCode: 500}
	cfg, err := config.LoadDefaultConfig(ctx)
	if err != nil {
		return fail, err
	}
	id, customer, sku := req.RequestContext.RequestID, req.QueryStringParameters["customer"], req.QueryStringParameters["sku"]

	db := dynamodb.NewFromConfig(cfg)
	found, err := db.GetItem(ctx, &dynamodb.GetItemInput{
		TableName: aws.String(os.Getenv("CATALOG_TABLE")),
		Key:       map[string]types.AttributeValue{"sku": &types.AttributeValueMemberS{Value: sku}},
	})
	if err != nil || found.Item == nil {
		return events.APIGatewayProxyResponse{StatusCode: 404}, err
	}

	orders := store.New(cfg)
	open, err := orders.CountByCustomer(ctx, "byCustomer", customer)
	if err != nil {
		return fail, err
	}
	if open > 20 {
		return events.APIGatewayProxyResponse{StatusCode: 429}, nil
	}
	if err := orders.Put(ctx, id, customer); err != nil {
		return fail, err
	}

	_, errTopic := sns.NewFromConfig(cfg).Publish(ctx, &sns.PublishInput{
		TopicArn: aws.String(os.Getenv("ORDER_TOPIC_ARN")),
		Message:  &id,
	})
	_, errBus := eventbridge.NewFromConfig(cfg).PutEvents(ctx, &eventbridge.PutEventsInput{
		Entries: []ebtypes.PutEventsRequestEntry{{
			EventBusName: aws.String(os.Getenv("EVENT_BUS_NAME")),
			Source:       aws.String("kettle.orders"),
			DetailType:   aws.String("OrderPlaced"),
			Detail:       aws.String(`{"orderId":"` + id + `"}`),
		}},
	})
	_, errAudit := sqs.NewFromConfig(cfg).SendMessage(ctx, &sqs.SendMessageInput{
		QueueUrl:    aws.String(os.Getenv("AUDIT_QUEUE_URL")),
		MessageBody: &id,
	})
	if err := errors.Join(errTopic, errBus, errAudit); err != nil {
		return fail, err
	}
	return events.APIGatewayProxyResponse{StatusCode: 201, Body: id}, nil
}

func main() { lambda.Start(handle) }
