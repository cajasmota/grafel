package main

import "github.com/gin-gonic/gin"

type RouteSrv struct{ r *gin.Engine }

func (s *RouteSrv) Routes() {
	s.r.GET("/srv", ping)
}

func typedLocal() {
	var r *gin.Engine
	r = gin.Default()
	r.GET("/typed", ping)
	g := r.Group("/typed-group")
	g.GET("/route", ping)
}

type CacheSrv struct{ c *Cache }

func (s *CacheSrv) Routes() {
	s.c.GET("/not-a-route-field", ping)
}

type Fake struct{ r *Cache }

type ShadowSrv struct{ r *gin.Engine }

func (s *ShadowSrv) Routes() {
	s.r.GET("/srv-shadow", ping)
	{
		s := &Fake{}
		s.r.GET("/false-shadow", ping)
	}
	s.r.GET("/srv-shadow-after", ping)
}

type HandlerSrv struct {
	r *gin.Engine
	h *H
}

func (s *HandlerSrv) Routes() {
	s.r.GET("/handler-field", s.h.Show)
}

type GroupSrv struct{ r *gin.RouterGroup }

func (s *GroupSrv) Setup(r *gin.RouterGroup) {
	s.r = r.Group("/pre")
}

func (s *GroupSrv) Routes() {
	s.r.GET("/x", ping)
	g := s.r
	g.GET("/alias", auth)
	s.r.GET("/again", ping)
}

func (s *GroupSrv) Change(r *gin.RouterGroup) {
	s.r = r.Group("/next")
}

func (s *GroupSrv) RoutesAfter() {
	s.r.GET("/y", ping)
}

type ChainSrv struct{ r *gin.RouterGroup }

func (s *ChainSrv) Routes(r *gin.RouterGroup) {
	s.r = r.Group("/first")
	s.r.GET("/a", ping)
	s.r = r.Group("/second")
	s.r.GET("/b", auth)
}

type GroupHandlerSrv struct {
	r *gin.RouterGroup
	h *H
}

func (s *GroupHandlerSrv) Setup(r *gin.RouterGroup, h *H) {
	s.r = r.Group("/handled")
	s.h = h
}

func (s *GroupHandlerSrv) Routes() {
	s.r.GET("/show", s.h.Show)
}

type UnknownGroupSrv struct{ r *Missing }

func (s *UnknownGroupSrv) Setup(r *gin.RouterGroup) {
	s.r = r.Group("/unknown")
}

func (s *UnknownGroupSrv) Routes() {
	s.r.GET("/nope", ping)
	g := s.r
	g.GET("/aliasnope", ping)
}

type NonRouterSrv struct{ c *Cache }

func (s *NonRouterSrv) Setup(r *gin.RouterGroup) {
	s.c = r.Group("/not-router")
}

func (s *NonRouterSrv) Routes() {
	s.c.GET("/guess", ping)
	g := s.c
	g.GET("/aliasguess", ping)
}
