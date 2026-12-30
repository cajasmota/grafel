package handlers

import "github.com/gin-gonic/gin"

var Handler = func(c *gin.Context) {}

func Register(r *gin.RouterGroup, h gin.HandlerFunc) {
	r.GET("/wx", h)
}
