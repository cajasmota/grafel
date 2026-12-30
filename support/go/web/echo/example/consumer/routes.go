package consumer

import "example.com/echoweb/wrapper"

func Install() {
	g := wrapper.NewGroup()
	g.GET("/from-wrapper", func(c *wrapper.Ctx) error { return nil })
}
