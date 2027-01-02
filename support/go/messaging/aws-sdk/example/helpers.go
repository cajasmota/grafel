package events

import (
	"context"
	"log"

	"github.com/aws/aws-sdk-go/aws"
	"github.com/aws/aws-sdk-go/service/sns"
	"github.com/aws/aws-sdk-go/service/sns/snsiface"
	"github.com/aws/aws-sdk-go/service/sqs"
	"github.com/aws/aws-sdk-go/service/sqs/sqsiface"
)

type OrderTopic struct{ SNS *sns.SNS }

func (c *OrderTopic) Publish(ctx context.Context, topic string, message string) error {
	in := sns.PublishInput{Message: &message, TopicArn: &topic}
	_, err := c.SNS.PublishWithContext(ctx, &in)
	return err
}

func Send(ctx context.Context, queue sqsiface.SQSAPI, url, message string) {
	queue.SendMessageWithContext(ctx, &sqs.SendMessageInput{MessageBody: aws.String(message), QueueUrl: &url})
}

func Relay(ctx context.Context, queue sqsiface.SQSAPI, url, message string) {
	Send(ctx, queue, url, message)
	if ctx.Err() != nil {
		Cycle(ctx, queue, url, message)
	}
}

func Cycle(ctx context.Context, queue sqsiface.SQSAPI, url, message string) {
	Relay(ctx, queue, url, message)
}

type OrderLog struct{ SNS snsiface.SNSAPI }

func (c OrderLog) Publish(ctx context.Context, topic, message string) {
	log.Print(message)
	c.SNS.Publish(&sns.PublishInput{Message: aws.String(topic)})
}

func Ignore(message string) { log.Print(message) }

func Replace(message *string) { *message = "replacement" }

type Text = string

func SendAlias(queue sqsiface.SQSAPI, url string, message Text) {
	queue.SendMessage(&sqs.SendMessageInput{MessageBody: &message, QueueUrl: &url})
}

func SendAny(queue sqsiface.SQSAPI, url string, v any) {
	queue.SendMessage(&sqs.SendMessageInput{MessageBody: aws.String(v.(string)), QueueUrl: &url})
}
