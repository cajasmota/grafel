package publisher

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
)

type Publisher struct {
	client *sqs.Client
	url    string
}

func New(client *sqs.Client, url string) *Publisher {
	return &Publisher{client: client, url: url}
}

// case 1: one shared publisher, another queue for each function.
func (p *Publisher) Send(ctx context.Context, body string) {
	p.client.SendMessage(ctx, &sqs.SendMessageInput{QueueUrl: aws.String(p.url), MessageBody: aws.String(body)})
}
