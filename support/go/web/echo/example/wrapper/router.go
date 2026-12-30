package wrapper

import "github.com/labstack/echo/v4"

type Ctx = echo.Context

type RG = echo.Group

func NewGroup() *echo.Group {
	return echo.New().Group("/ewrapped")
}
