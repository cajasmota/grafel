package main

import (
	"encoding/json"

	"github.com/aws/aws-lambda-go/events"
	"github.com/aws/aws-lambda-go/lambda"
)

type OrderEvent struct {
	OrderID string `json:"orderId"`
}

func HandleOther(event events.SQSEvent) error {
	for _, record := range event.Records {
		var msg OrderEvent
		if err := json.Unmarshal([]byte(record.Body), &msg); err != nil {
			return err
		}
	}
	return nil
}

func HandleNotifications(event events.SNSEvent) error {
	for _, record := range event.Records {
		body := record.SNS.Message
		data := []byte(body)
		var msg OrderEvent
		if err := json.Unmarshal(data, &msg); err != nil {
			return err
		}
	}
	return nil
}

func HandleEnvelopes(event events.SQSEvent) error {
	for _, record := range event.Records {
		var envelope events.SNSEntity
		if err := json.Unmarshal([]byte(record.Body), &envelope); err != nil {
			return err
		}
		var msg OrderEvent
		if err := json.Unmarshal([]byte(envelope.Message), &msg); err != nil {
			return err
		}
	}
	return nil
}

func HandleOrders(event events.SQSEvent) error {
	for _, record := range event.Records {
		if err := decode(record.Body); err != nil {
			return err
		}
	}
	return nil
}

type Worker struct{}

func (w *Worker) decode(body string) error {
	var msg OrderEvent
	return json.Unmarshal([]byte(body), &msg)
}

func (w *Worker) Handle(event events.SQSEvent) error {
	for _, record := range event.Records {
		if err := w.decode(record.Body); err != nil {
			return err
		}
	}
	return nil
}

func fromMessage(message events.SQSMessage) (msg OrderEvent, err error) {
	err = json.Unmarshal([]byte(message.Body), &msg)
	return
}

func fromRecord(record events.SNSEventRecord) (msg OrderEvent, err error) {
	err = json.Unmarshal([]byte(record.SNS.Message), &msg)
	return
}

// Its text comes from nowhere that is known: no message.
func parse(text string) OrderEvent {
	var msg OrderEvent
	json.Unmarshal([]byte(text), &msg)
	return msg
}

func ignore(body []byte) {}

func HandleEmpty(event events.SQSEvent) error {
	var msg OrderEvent
	parse("{}")
	ignore(nil)
	return json.Unmarshal([]byte{}, &msg)
}

func HandleRequest(request events.APIGatewayProxyRequest) error {
	var msg OrderEvent
	return json.Unmarshal([]byte(request.Body), &msg)
}

func HandleUntyped(event events.SQSEvent) error {
	for _, record := range event.Records {
		var msg map[string]interface{}
		if err := json.Unmarshal([]byte(record.Body), &msg); err != nil {
			return err
		}
	}
	return nil
}

func main() {
	retry(HandleOther)
	lambda.Start(HandleOrders)
}

func retry(handler func(events.SQSEvent) error) {}
