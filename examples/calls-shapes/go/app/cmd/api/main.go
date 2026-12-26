package main

import (
	"context"

	"github.com/aws/aws-lambda-go/lambda"

	"example.com/lib/client"
)

type Handler struct{ sender client.Sender }

func (h *Handler) Handle(ctx context.Context) {
	h.sender.Enqueue(ctx)
}

func main() {
	h := &Handler{sender: client.NewSender(nil)}
	lambda.Start(h.Handle)
}
