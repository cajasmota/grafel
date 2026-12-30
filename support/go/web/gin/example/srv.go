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
