package main

import . "github.com/gin-gonic/gin"

func dotGin(r *RouterGroup, h HandlerFunc) {
	r.GET("/dot", h)
}
