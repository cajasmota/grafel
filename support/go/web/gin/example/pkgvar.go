package main

import "github.com/gin-gonic/gin"

type Handler struct{}

func (h *Handler) Show(c *gin.Context) {}

var pkgVar Handler
