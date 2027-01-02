package main

import (
	"sync"

	"github.com/labstack/echo/v4"

	"example.com/echoweb/factory"
	"example.com/echoweb/handler"
	missing "example.com/echoweb/missing"
	ohandler "example.com/echoweb/otherhandler"
	hp "example.com/echoweb/receiver"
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
	crossCases(r)
	argumentRoutes(r)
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

func crossCases(g *echo.Echo) {
	fromFactory := factory.New()
	g.GET("/factory-alias", fromFactory.CurrentUser)
	direct := &handler.Handler{}
	g.GET("/handler-direct", direct.CurrentUser)
	other := &ohandler.Handler{}
	g.GET("/other-handler", other.CurrentUser)
	unknown := factory.NewUnknown()
	g.GET("/unknown-return", unknown.CurrentUser)
	var absent *missing.Handler
	g.GET("/missing-handler", absent.CurrentUser)
	h := &hp.H{}
	h.Reg(g.Group("/two"), func(c echo.Context) error { return nil })
	dot := factory.NewDot()
	g.GET("/dot-factory", dot.CurrentUser)
	ra := &hp.A{}
	ra.Reg(g.Group("/aa"), func(c echo.Context) error { return nil })
	rb := &hp.B{}
	rb.Reg(g.Group("/bb"), func(c echo.Context) error { return nil })
}

var initR *echo.Group

func init() {
	initR = echo.New().Group("/init")
	initR.GET("/anon", func(c echo.Context) error { return nil })
	h := handler.NewHandler()
	initR.GET("/named", h.CurrentUser)
}

type routeList struct{}

func (routeList) Add(verb, path string, h echo.HandlerFunc) {}

const removeVerb = "DELETE"

func argumentRoutes(e *echo.Echo) {
	e.Add(removeVerb, "/remove", copiedHandler)
	e.Group("/batch").Match([]string{"GET", "POST"}, "/items", func(c echo.Context) error { return nil })
	list := routeList{}
	list.Add("DELETE", "/not-an-endpoint", copiedHandler)
	var wg sync.WaitGroup
	wg.Add(1)
	wg.Done()
}

func unknownVerbRoute(e *echo.Echo, verb string) {
	e.Add(verb, "/unknown-verb", copiedHandler)
}
