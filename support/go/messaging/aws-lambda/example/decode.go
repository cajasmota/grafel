package main

import (
	"encoding/json"

	"github.com/aws/aws-lambda-go/events"
)

func decode(body string) error {
	var msg OrderEvent
	return json.Unmarshal([]byte(body), &msg)
}

func decodeReassigned(event events.SQSMessage) error {
	var msg OrderEvent
	body := event.Body
	body = "ping"
	return json.Unmarshal([]byte(body), &msg)
}

func decodeWrapped(event events.SQSMessage, inner string) error {
	var msg OrderEvent
	body := event.Body
	if inner != "" {
		body = inner
	}
	return json.Unmarshal([]byte(body), &msg)
}
