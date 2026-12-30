package main

import (
	"github.com/labstack/echo/v4"

	"example.com/echoweb/handler"
)

type RouteSrv struct{ e *echo.Echo }

func (s *RouteSrv) Routes() {
	h := handler.NewHandler()
	s.e.GET("/e", h.CurrentUser)
}

func typedLocal() {
	var e *echo.Echo
	e = echo.New()
	h := handler.NewHandler()
	e.GET("/typed", h.CurrentUser)
	g := e.Group("/typed-group")
	g.GET("/route", h.CurrentUser)
}

type CacheSrv struct{ c *Cache }

func (s *CacheSrv) Routes() {
	h := handler.NewHandler()
	s.c.GET("/not-a-route-field", h.CurrentUser)
}
