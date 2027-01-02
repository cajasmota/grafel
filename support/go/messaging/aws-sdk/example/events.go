package events

import (
	"context"
	"encoding/json"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/sns"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
)

type Event struct{ ID string }

func Forward(ctx context.Context, topic *sns.Client, queue *sqs.Client, event Event) {
	data, _ := json.Marshal(event)
	topic.Publish(ctx, &sns.PublishInput{Message: aws.String(string(data))})
	queue.SendMessage(ctx, &sqs.SendMessageInput{MessageBody: aws.String(string(data))})
}
