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

type GroupSrv struct{ g *echo.Group }

func (s *GroupSrv) Setup(g *echo.Group) {
	s.g = g.Group("/pre")
}

func (s *GroupSrv) Routes() {
	h := handler.NewHandler()
	s.g.GET("/x", h.CurrentUser)
	s.g.GET("/again", h.UpdateUser)
}

func (s *GroupSrv) Change(g *echo.Group) {
	s.g = g.Group("/next")
}

func (s *GroupSrv) RoutesAfter() {
	h := handler.NewHandler()
	s.g.GET("/y", h.CurrentUser)
}

type ChainSrv struct{ g *echo.Group }

func (s *ChainSrv) Routes(g *echo.Group) {
	h := handler.NewHandler()
	s.g = g.Group("/first")
	s.g.GET("/a", h.CurrentUser)
	s.g = g.Group("/second")
	s.g.GET("/b", h.CurrentUser)
}

type UnknownGroupSrv struct{ g *Missing }

func (s *UnknownGroupSrv) Setup(g *echo.Group) {
	s.g = g.Group("/unknown")
}

func (s *UnknownGroupSrv) Routes() {
	h := handler.NewHandler()
	s.g.GET("/nope", h.CurrentUser)
}

type NonRouterSrv struct{ c *Cache }

func (s *NonRouterSrv) Setup(g *echo.Group) {
	s.c = g.Group("/not-router")
}

func (s *NonRouterSrv) Routes() {
	h := handler.NewHandler()
	s.c.GET("/guess", h.CurrentUser)
}
