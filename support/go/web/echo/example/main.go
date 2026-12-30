package main

import (
	"github.com/labstack/echo/v4"

	"example.com/echoweb/handler"
)

type Cache struct{}

func (Cache) GET(path string, h echo.HandlerFunc) {}

func mount(r *echo.Echo, x *handler.Handler) {
	r.GET("/param", x.CurrentUser)
}

func orphan(g *echo.Group, x *handler.Handler) {
	g.GET("/orphan", x.CurrentUser)
}

func Register(g *echo.Group) {}

func main() {
	r := echo.New()
	r.GET("/swagger/*", func(c echo.Context) error { return nil })

	v1 := r.Group("/api")
	v2 := r.Group("/v2")
	h := handler.NewHandler()
	h.Register(v1)
	h.Register(v2)
	v3 := r.Group("/bad")
	Register(v3)

	h2 := &handler.Handler{}
	r.GET("/lit", h2.CurrentUser)
	r.GET("/new", h.CurrentUser)
	mount(r, h)
	wrapEcho(WrapG{v1.Group("/ewrap")}, h.CurrentUser)
	echoDot(r.Group("/edot"), h.CurrentUser)

	// Not an echo router: the same method name on another type is no endpoint.
	cache := Cache{}
	cache.GET("/not-a-route", h.CurrentUser)
	withCopied(r.Group("/copy"), copiedHandler)
	withCopied(r.Group("/copy-anon"), func(c echo.Context) error { return nil })

	Install(v1, h)
	r.Start(":8080")
}

type AltHandler struct{}

func (a *AltHandler) CurrentUser(c echo.Context) error { return nil }

type GroupAlias = echo.Group

type WrapG struct{ *GroupAlias }

func wrapEcho(g WrapG, h echo.HandlerFunc) {
	g.GET("/wrap", h)
	sub := g.Group("/sub")
	sub.GET("/route", h)
}

type MethodSource struct{}

func (MethodSource) Get() *handler.Handler { return &handler.Handler{} }

func methodReturn(r *echo.Echo, h MethodSource) {
	alt := &AltHandler{}
	alt.CurrentUser(nil)
	r.GET("/method-return", h.Get().CurrentUser)
}

func copiedHandler(c echo.Context) error { return nil }

func withCopied(g *echo.Group, h echo.HandlerFunc) {
	hh := h
	g.GET("/copied", hh)
}

var initR *echo.Group

func init() {
	initR = echo.New().Group("/init")
	initR.GET("/anon", func(c echo.Context) error { return nil })
	h := handler.NewHandler()
	initR.GET("/named", h.CurrentUser)
}
