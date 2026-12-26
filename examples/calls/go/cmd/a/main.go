package main

import (
	"context"
	"os"

	"github.com/aws/aws-lambda-go/lambda"
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/sqs"
	"github.com/caarlos0/env/v11"

	"example.com/shop/config"
	"example.com/shop/names"
	"example.com/shop/publisher"
	"example.com/shop/repo"
)

var client *sqs.Client

type Bus struct{}

func (b Bus) Publish(ctx context.Context, m string) {}

func handle(ctx context.Context, key string) error {
	var cfg config.Config
	env.Parse(&cfg)
	p := publisher.New(client, os.Getenv("QUEUE_URL"))
	p.Send(ctx, "x")
	o := repo.NewOrders(nil, cfg.Table)
	o.Put(ctx)
	o.PutAll(ctx, nil)
	o.Partner(ctx)
	// case 3: a constant of another package.
	client.SendMessage(ctx, &sqs.SendMessageInput{QueueUrl: aws.String(names.Legacy)})
	urls := map[string]string{}
	// case 5: no link, picked while running.
	client.SendMessage(ctx, &sqs.SendMessageInput{QueueUrl: aws.String(urls[key])})
	// case 6: no link, the variable is not set for this function.
	client.SendMessage(ctx, &sqs.SendMessageInput{QueueUrl: aws.String(os.Getenv("MISSING"))})
	// case 8: no link, our own Publish and no library call.
	Bus{}.Publish(ctx, "m")
	return nil
}

func main() {
	lambda.Start(handle)
}
