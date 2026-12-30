package consumer

import "example.com/ginweb/wrapper"

func Install() {
	r := wrapper.NewGroup()
	r.GET("/from-wrapper", func(c *wrapper.Ctx) {})
}
