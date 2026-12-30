package main

import "github.com/gin-gonic/gin"

type XSrv struct{ r *gin.RouterGroup }

func (s *XSrv) Setup(r *gin.RouterGroup) {
	s.r = r.Group("/pre")
}

type CrossNonSrv struct{ c *Cache }

func (s *CrossNonSrv) Setup(r *gin.RouterGroup) {
	s.c = r.Group("/cross-not-router")
}
