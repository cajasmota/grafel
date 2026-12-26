package main

import (
	"context"

	"github.com/segmentio/kafka-go"
)

func publishInvoice() {
	writer := kafka.NewWriter(kafka.WriterConfig{
		Brokers: []string{"localhost:9092"},
		Topic:   "invoices.created",
	})
	writer.WriteMessages(context.Background(), kafka.Message{Topic: "invoices.created"})
}
