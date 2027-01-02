package main

import "encoding/json"

func decode(body string) error {
	var msg OrderEvent
	return json.Unmarshal([]byte(body), &msg)
}
