package client

import (
	"context"
	"os"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
)

type Sender interface {
	Enqueue(ctx context.Context)
}

type sqsSender struct{ c *sqs.Client }

func NewSender(c *sqs.Client) Sender { return &sqsSender{c: c} }

// s7: reached through an interface, a constructor and lambda.Start(h.Handle).
func (s *sqsSender) Enqueue(ctx context.Context) {
	s.c.SendMessage(ctx, &sqs.SendMessageInput{QueueUrl: aws.String(os.Getenv("JOBS_URL"))})
}
