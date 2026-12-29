package main

import (
	"context"

	"github.com/segmentio/kafka-go"
)

func writerLiteral(ctx context.Context, a string, v []byte) {
	w := &kafka.Writer{Addr: kafka.TCP(a), Topic: "orders"}
	w.WriteMessages(ctx, kafka.Message{Value: v})
}

func writerConfig(ctx context.Context, a string, v []byte) {
	w := kafka.NewWriter(kafka.WriterConfig{Addr: kafka.TCP(a), Topic: "orders"})
	w.WriteMessages(ctx, kafka.Message{Value: v})
}

func messageTopic(ctx context.Context, a string, v []byte) {
	w := &kafka.Writer{Addr: kafka.TCP(a)}
	w.WriteMessages(ctx, kafka.Message{Topic: "audit", Value: v})
}

func readMessage(ctx context.Context, a string) {
	r := kafka.NewReader(kafka.ReaderConfig{Brokers: []string{a}, Topic: "orders"})
	r.ReadMessage(ctx)
}

func fetchMessage(ctx context.Context, a string) {
	r := kafka.NewReader(kafka.ReaderConfig{Brokers: []string{a}, Topic: "orders"})
	r.FetchMessage(ctx)
}

type ProjectWriter struct{}

func (ProjectWriter) WriteMessages(ctx context.Context, msgs ...kafka.Message) error {
	return nil
}

func projectWriter(ctx context.Context) {
	var w ProjectWriter
	w.WriteMessages(ctx, kafka.Message{Topic: "project-topic"})
}

type PgBoss struct{}

func (PgBoss) send(queue string) {}

func ownBoss() {
	b := PgBoss{}
	b.send("not-a-queue")
}

func unknownTopic(ctx context.Context, a, topic string, v []byte) {
	w := &kafka.Writer{Addr: kafka.TCP(a)}
	w.WriteMessages(ctx, kafka.Message{Topic: topic, Value: v})
}

func missingTopic(ctx context.Context, a string, v []byte) {
	w := &kafka.Writer{Addr: kafka.TCP(a)}
	w.WriteMessages(ctx, kafka.Message{Value: v})
}
