package orders

import (
	"context"
	"encoding/json"

	"github.com/aws/aws-sdk-go-v2/aws"
	queue "github.com/aws/aws-sdk-go-v2/service/sqs"
)

type OrderEvent struct {
	OrderID string `json:"orderId"`
}

func SendOrder(ctx context.Context, client *queue.Client, msg OrderEvent, url string) {
	b, _ := json.Marshal(msg)
	in := &queue.SendMessageInput{MessageBody: aws.String(string(b)), QueueUrl: &url}
	client.SendMessage(ctx, in)
}
