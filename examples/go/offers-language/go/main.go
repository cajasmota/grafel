package main

import "github.com/gin-gonic/gin"

func ping(c *gin.Context) {}

func main() {
	r := gin.Default()
	other := gin.Default()
	r.use("/not", other)
	other.GET("/x", ping)
	r.GET("/real", ping)
}
