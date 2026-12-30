package wrapper

import "github.com/gin-gonic/gin"

type Ctx = gin.Context

type RG = gin.RouterGroup

func NewGroup() *gin.RouterGroup {
	return gin.Default().Group("/wrapped")
}
