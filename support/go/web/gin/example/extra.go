package main

import (
	"example.com/ginweb/handlers"

	"github.com/gin-gonic/gin"
)

type T struct{ *gin.Engine }

func withParam(r *gin.RouterGroup, fn gin.HandlerFunc) {
	r.GET("/fnparam", fn)
}

func withHandler(r *gin.RouterGroup, fn gin.HandlerFunc) {
	r.GET("/h", fn)
}

func extra(r *gin.RouterGroup, n int) {
	t := T{}
	t.GET("/t", ping)
	withParam(r.Group("/w"), ping)
	r.GET("/pkgvar-other", handlers.Handler)

	var bl func(*gin.Context)
	if n > 0 {
		bl = func(c *gin.Context) {}
	} else {
		bl = func(c *gin.Context) {}
	}
	r.GET("/branch-lit", bl)

	withHandler(r.Group("/one"), ping)
	withHandler(r.Group("/two"), auth)
	withHandler(r.Group("/anon"), func(c *gin.Context) {})
	anonHandler := func(c *gin.Context) {}
	withHandler(r.Group("/var"), anonHandler)

	f2 := ping
	f2 = func(c *gin.Context) {}
	r.GET("/assigned-lit", f2)

	s := S{r.Group("/a")}
	s.GET("/b", ping)
	g := t.Group("/tg")
	g.GET("/y", ping)
}

type S struct{ *gin.RouterGroup }

func innerDeep(r *gin.RouterGroup, h gin.HandlerFunc) {
	r.GET("/in", h)
}

func outerDeep(r *gin.RouterGroup, h gin.HandlerFunc) {
	innerDeep(r.Group("/x"), h)
}

func shadowCases(r *gin.RouterGroup, n int) {
	g := r.Group("/shadow")
	if n > 0 {
		g := g.Group("/in")
		g.GET("/p", ping)
	}
	g.GET("/p", auth)

	blk := r.Group("/shadow-blk")
	{
		blk := blk.Group("/in")
		blk.GET("/q", ping)
	}
	blk.GET("/q", auth)

	h := &A{}
	if n > 0 {
		h := &H{}
		r.GET("/shadow/inner", h.Show)
	}
	r.GET("/shadow/outer", h.Show)
	r.GET("/shadow/after", h.Show)

	hc := &A{}
	{
		hc := &H{}
		r.GET("/shadow-blk/inner", hc.Show)
	}
	r.GET("/shadow-blk/outer", hc.Show)
	r.GET("/pkgvar-method", pkgVar.Show)
}

// Go aliases of router and handler types, direct and forwarded handler parameters, and lookalikes that are not routes.
type RG = gin.RouterGroup
type CacheAlias = Cache

func aliasGroup(r *RG) {
	r.GET("/alias", ping)
}

func aliasNotRouter(c *CacheAlias) {
	c.GET("/not-a-route-alias", ping)
}

func directForward(r *gin.RouterGroup, h gin.HandlerFunc) {
	r.GET("/x", h)
}

func forwardThrough(r *gin.RouterGroup, h gin.HandlerFunc) {
	directForward(r.Group("/in"), h)
}

func leftForward(r *gin.RouterGroup, h gin.HandlerFunc) {
	directForward(r.Group("/left"), h)
}

func rightForward(r *gin.RouterGroup, h gin.HandlerFunc) {
	directForward(r.Group("/right"), h)
}

func forwardLookalike(c *Cache, h gin.HandlerFunc) {
	c.GET("/not-a-route-forward", h)
}

type K struct{}

func (k *K) Show(c *gin.Context) {}

type L struct{}

func (l *L) Show(c *gin.Context) {}

func multiCases(r *gin.RouterGroup, router *gin.RouterGroup) {
	h1, h2 := func(c *gin.Context) { ping(c) }, func(c *gin.Context) { auth(c) }
	r.GET("/one", h1)
	r.GET("/two", h2)
	k1, k2 := &K{}, &K{}
	r.GET("/k", k1.Show)
	r.GET("/k2", k2.Show)
	l := &L{}
	r.GET("/l", l.Show)
	r1, r2 := gin.Default(), gin.Default()
	g1, g2 := r1.Group("/mg1"), r2.Group("/mg2")
	g1.GET("/g", ping)
	g2.GET("/g", auth)
	c1, rg := &Cache{}, router.Group("/mixed")
	c1.GET("/not-a-route-multi", ping)
	rg.GET("/g", ping)
}

var pkgG = gin.Default()

type GS struct{ *gin.RouterGroup }

type WrapS struct{ *gin.RouterGroup }

func wrapParam(w WrapS, h gin.HandlerFunc) {
	w.GET("/wrap", h)
	sub := w.Group("/wrapgroup")
	sub.GET("/route", h)
}

func extraRegressions(r *gin.RouterGroup) {
	pkgG = pkgG.Group("/pkgroot")
	pkgG.GET("/p", ping)
	handlers.Register(r.Group("/w2"), func(c *gin.Context) {})
	handlers.Register(r.Group("/w3"), ping)
	gs := GS{r.Group("/g")}
	gs.GET("/g-embed", func(c *gin.Context) {})
	wrapParam(WrapS{r.Group("/wpre")}, ping)
	wrapParam(WrapS{r.Group("/wpre2")}, auth)
	withCopied(r.Group("/copy"), ping)
	withCopied(r.Group("/copy-anon"), func(c *gin.Context) {})
}

type MethodSource struct{}

func (MethodSource) Get() *L { return &L{} }

func methodReturn(r *gin.RouterGroup, v MethodSource) {
	k := &K{}
	k.Show(nil)
	r.GET("/method-return", v.Get().Show)
}

func withCopied(r *gin.RouterGroup, fn gin.HandlerFunc) {
	hh := fn
	r.GET("/copied", hh)
}

var initR *gin.RouterGroup

func init() {
	initR = gin.Default().Group("/init")
	initR.GET("/anon", func(c *gin.Context) {})
	initR.GET("/named", ping)
}
