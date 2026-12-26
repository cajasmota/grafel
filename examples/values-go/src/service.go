package app

import (
	"fmt"
	"net/http"
	"os"
)

type Client struct {
	Base string
}

func NewClient(base string) *Client {
	return &Client{Base: base}
}

func (c *Client) SendBase() string {
	return send(c.Base)
}

type Empty struct {
	Missing string
}

func (e *Empty) Read() string {
	return send(e.Missing)
}

type Loop struct {
	A string
	B string
}

func (l *Loop) Cycle() string {
	_ = Loop{A: l.B, B: l.A}
	send(l.A)
	return l.B
}

func Use() {
	c := NewClient("/v1")
	send(fmt.Sprintf("%s/%d", BasePath, 1))
	send(os.Getenv("SERVICE_URL"))
	send(http.MethodGet)
	var cl http.Client
	send(cl)
	send(BasePath)
	send(c.SendBase())
}

func FetchItems() {
	http.Get("/items")
}

func FetchPath(path string) {
	http.Get(path)
}

func UseFetch() {
	FetchPath("/orders")
}
