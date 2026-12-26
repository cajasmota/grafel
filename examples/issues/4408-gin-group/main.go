package main

import "github.com/gin-gonic/gin"

func listItems(c *gin.Context) {}
func listUsers(c *gin.Context) {}

func main() {
	r := gin.Default()
	v1 := r.Group("/v1")
	v1.GET("/items", listItems)
	admin := v1.Group("/admin")
	admin.GET("/users", listUsers)
	r.Run()
}
