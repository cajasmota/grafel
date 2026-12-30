package otherhandler

import "github.com/labstack/echo/v4"

type Handler struct{}

func (h *Handler) CurrentUser(c echo.Context) error { return nil }
