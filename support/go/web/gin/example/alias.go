package main

import "example.com/ginweb/wrapper"

func Install(g *wrapper.RG, h *H) {
	g.GET("/x", h.Show)
}
