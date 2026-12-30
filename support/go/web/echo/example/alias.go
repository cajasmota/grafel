package main

import (
	"example.com/echoweb/handler"
	"example.com/echoweb/wrapper"
)

func Install(g *wrapper.RG, x *handler.Handler) {
	g.GET("/x", x.CurrentUser)
}
