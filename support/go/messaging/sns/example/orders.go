package notifications

import (
	"context"
	"encoding/json"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/sns"
)

type OrderEvent struct {
	OrderID string `json:"orderId"`
}

func Ping(ctx context.Context, client *sns.Client, msg OrderEvent) {
	_, _ = json.Marshal(msg)
	client.Publish(ctx, &sns.PublishInput{Message: aws.String("ping")})
}

func SendOrder(ctx context.Context, client *sns.Client, msg OrderEvent, topic string) error {
	b, err := json.Marshal(msg)
	if err != nil {
		return err
	}
	_, err = client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b)), TopicArn: &topic})
	return err
}

func SendAssigned(ctx context.Context, client *sns.Client, msg OrderEvent) {
	b, _ := json.Marshal(msg)
	_, _ = client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b))})
}

func SendInput(ctx context.Context, client *sns.Client, msg OrderEvent) error {
	b, _ := json.Marshal(msg)
	in := &sns.PublishInput{Message: aws.String(string(b))}
	_, err := client.Publish(ctx, in)
	return err
}

func SendLatest(ctx context.Context, client *sns.Client, msg OrderEvent) {
	b := []byte("ping")
	b, _ = json.Marshal(msg)
	in := &sns.PublishInput{Message: aws.String("ping")}
	in.Message = aws.String(string(b))
	client.Publish(ctx, in)
}

func ReassignedText(ctx context.Context, client *sns.Client, msg OrderEvent) {
	b, _ := json.Marshal(msg)
	b = []byte("x")
	client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b))})
}

func ReassignedInput(ctx context.Context, client *sns.Client, msg OrderEvent) {
	b, _ := json.Marshal(msg)
	in := &sns.PublishInput{Message: aws.String(string(b))}
	in = &sns.PublishInput{Message: aws.String("ping")}
	client.Publish(ctx, in)
}

func ReassignedField(ctx context.Context, client *sns.Client, msg OrderEvent) {
	b, _ := json.Marshal(msg)
	in := &sns.PublishInput{Message: aws.String(string(b))}
	in.Message = aws.String("ping")
	client.Publish(ctx, in)
}

func ReassignedInBranch(ctx context.Context, client *sns.Client, msg OrderEvent, ping bool) {
	b, _ := json.Marshal(msg)
	if ping {
		b = []byte("x")
	}
	client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b))})
}

func ReassignedInLoop(ctx context.Context, client *sns.Client, msg OrderEvent, sends int) {
	b, _ := json.Marshal(msg)
	for i := 0; i < sends; i++ {
		client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b))})
		b = []byte("ping")
	}
}

func ReassignedAfterClosure(ctx context.Context, client *sns.Client, msg OrderEvent) {
	b, _ := json.Marshal(msg)
	send := func() { client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b))}) }
	b = []byte("ping")
	send()
}

func ReassignedInClosure(ctx context.Context, client *sns.Client, msg OrderEvent) {
	b, _ := json.Marshal(msg)
	func() { b = []byte("ping") }()
	client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b))})
}

func SendInClosure(ctx context.Context, client *sns.Client, msg OrderEvent) {
	b := []byte("ping")
	b, _ = json.Marshal(msg)
	go func() { client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b))}) }()
}

func ReassignedByRange(ctx context.Context, client *sns.Client, msg OrderEvent, others [][]byte) {
	b, _ := json.Marshal(msg)
	for _, b = range others {
	}
	client.Publish(ctx, &sns.PublishInput{Message: aws.String(string(b))})
}
