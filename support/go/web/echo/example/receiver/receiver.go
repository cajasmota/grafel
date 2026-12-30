package receiver

import "github.com/labstack/echo/v4"

type H struct{}

func (h *H) Reg(g *echo.Group, fn echo.HandlerFunc) {
	g.GET("/registered", fn)
}

type A struct{}

func (a *A) Reg(g *echo.Group, fn echo.HandlerFunc) {
	g.GET("/from-a", fn)
}

type B struct{}

func (b *B) Reg(g *echo.Group, fn echo.HandlerFunc) {
	g.GET("/from-b", fn)
}
