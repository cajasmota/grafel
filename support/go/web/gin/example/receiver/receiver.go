package receiver

import "github.com/gin-gonic/gin"

type H struct{}

func (h *H) Reg(g *gin.RouterGroup, fn gin.HandlerFunc) {
	g.GET("/registered", fn)
}

type A struct{}

func (a *A) Reg(g *gin.RouterGroup, fn gin.HandlerFunc) {
	g.GET("/from-a", fn)
}

type B struct{}

func (b *B) Reg(g *gin.RouterGroup, fn gin.HandlerFunc) {
	g.GET("/from-b", fn)
}
