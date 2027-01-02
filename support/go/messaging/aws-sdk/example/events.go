package events

import (
	"context"
	"encoding/json"

	aws1 "github.com/aws/aws-sdk-go/aws"
	sns1 "github.com/aws/aws-sdk-go/service/sns"
	sqs1 "github.com/aws/aws-sdk-go/service/sqs"
	"github.com/aws/aws-sdk-go/service/sqs/sqsiface"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/sns"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
)

type Event struct{ ID string }
type OrderEvent struct{ ID string }
type UpdatedEvent struct{ ID string }

func Forward(ctx context.Context, topic *sns.Client, queue *sqs.Client, event Event) {
	data, _ := json.Marshal(event)
	topic.Publish(ctx, &sns.PublishInput{Message: aws.String(string(data))})
	queue.SendMessage(ctx, &sqs.SendMessageInput{MessageBody: aws.String(string(data))})
}

func Announce(ctx context.Context, orders *OrderTopic, arn string, event OrderEvent) {
	data, _ := json.Marshal(event)
	orders.Publish(ctx, arn, string(data))
}

func ThroughCycle(ctx context.Context, queue sqsiface.SQSAPI, url string, event OrderEvent) {
	data, _ := json.Marshal(event)
	Cycle(ctx, queue, url, string(data))
}

func DirectBoth(ctx context.Context, topic *sns1.SNS, queue *sqs1.SQS, topicV2 *sns.Client, event OrderEvent, other Event, updated UpdatedEvent, mapMessage map[string]string) {
	data, _ := json.Marshal(event)
	topic.Publish(&sns1.PublishInput{Message: aws1.String(string(data))})
	otherData, _ := json.Marshal(other)
	message := string(otherData)
	queue.SendMessage(&sqs1.SendMessageInput{MessageBody: &message})
	updatedData, _ := json.Marshal(updated)
	topicV2.Publish(ctx, &sns.PublishInput{Message: aws.String(string(updatedData))})
	mapData, _ := json.Marshal(mapMessage)
	topic.Publish(&sns1.PublishInput{Message: aws1.String(string(mapData))})
}

func WrongTopic(ctx context.Context, orders *OrderTopic, event OrderEvent) {
	data, _ := json.Marshal(event)
	orders.Publish(ctx, string(data), "literal")
}

func WrongReceiver(ctx context.Context, logger OrderLog, arn string, event OrderEvent) {
	data, _ := json.Marshal(event)
	logger.Publish(ctx, arn, string(data))
}

func OnlyLogs(event OrderEvent) {
	data, _ := json.Marshal(event)
	Ignore(string(data))
}

func Overwritten(ctx context.Context, orders *OrderTopic, arn string, event OrderEvent) {
	data, _ := json.Marshal(event)
	data = []byte("literal")
	orders.Publish(ctx, arn, string(data))
}

func WrittenThroughPointer(client *sns1.SNS, event OrderEvent) {
	data, _ := json.Marshal(event)
	msg := string(data)
	ptr := &msg
	*ptr = "replacement"
	client.Publish(&sns1.PublishInput{Message: &msg})
}

func PassedByAddress(client *sns1.SNS, event OrderEvent) {
	data, _ := json.Marshal(event)
	msg := string(data)
	Replace(&msg)
	client.Publish(&sns1.PublishInput{Message: aws1.String(msg)})
}

func DeferredThenWritten(client *sns1.SNS, event OrderEvent) {
	data, _ := json.Marshal(event)
	msg := "literal"
	msg = string(data)
	defer client.Publish(&sns1.PublishInput{Message: &msg})
	msg = "replacement"
}

func WrittenBeforeDefer(client *sns1.SNS, event OrderEvent) {
	data, _ := json.Marshal(event)
	msg := "literal"
	msg = string(data)
	defer client.Publish(&sns1.PublishInput{Message: &msg})
}

func ParenthesizedMethod(ctx context.Context, orders *OrderTopic, arn string, event OrderEvent) {
	data, _ := json.Marshal(event)
	((*OrderTopic).Publish)(orders, ctx, arn, string(data))
}

func ParenthesizedWrongTopic(ctx context.Context, orders *OrderTopic, event OrderEvent) {
	data, _ := json.Marshal(event)
	((*OrderTopic).Publish)(orders, ctx, string(data), "literal")
}

func ThroughAlias(queue sqsiface.SQSAPI, url string, event OrderEvent) {
	data, _ := json.Marshal(event)
	SendAlias(queue, url, string(data))
}

func ThroughAny(queue sqsiface.SQSAPI, url string, event OrderEvent) {
	data, _ := json.Marshal(event)
	SendAny(queue, url, string(data))
}
