package handler

import "github.com/labstack/echo/v4"

type Handler struct{}

func NewHandler() *Handler { return &Handler{} }

func (h *Handler) Register(v1 *echo.Group) {
	jwt := func(next echo.HandlerFunc) echo.HandlerFunc { return next }
	user := v1.Group("/user", jwt)
	user.GET("", h.CurrentUser, jwt)
	user.PUT("/:id", h.UpdateUser)
	user.POST("/temp", func(c echo.Context) error { return nil }, jwt)
}

func (h *Handler) CurrentUser(c echo.Context) error { return nil }

func (h *Handler) UpdateUser(c echo.Context) error { return nil }
