package main

import . "github.com/labstack/echo/v4"

func echoDot(g *Group, h HandlerFunc) {
	g.GET("/dot", h)
}
