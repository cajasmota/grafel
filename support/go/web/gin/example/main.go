package main

import (
	"github.com/gin-gonic/gin"

	handler "example.com/ginweb/handler"
	"example.com/ginweb/factory"
	missing "example.com/ginweb/missing"
	ohandler "example.com/ginweb/otherhandler"
	hp "example.com/ginweb/receiver"
	"example.com/ginweb/users"
)

type Cache struct{}

func (Cache) GET(path string, h func(*gin.Context)) {}

type H struct{}

type E struct{ H }

type HH = H

type A struct{}

func NewH() *H { return &H{} }

func (h *H) Show(c *gin.Context) {}

func (a *A) Show(c *gin.Context) {}

var pkgHandler = func(c *gin.Context) { ping(c) }

func ping(c *gin.Context) {}

func auth(c *gin.Context) {}

func mount(router *gin.RouterGroup, h *H) {
	router.GET("/show", h.Show)
}

func reassign(r *gin.RouterGroup, h *H) {
	r = r.Group("/root")
	r.GET("/x", h.Show)
}

func orphan(router *gin.RouterGroup) {
	router.GET("/orphan", ping)
}

func main() {
	r := gin.Default()
	v1 := r.Group("/api")
	v2 := r.Group("/v2")
	users.UsersRegister(v1.Group("/users"))
	users.UsersRegister(v2.Group("/users"))
	v1.GET("/ping/:id", auth, ping)
	r.GET("/site/*filepath", ping)
	r.GET("/health", func(c *gin.Context) {})

	h := &H{}
	r.GET("/lit", h.Show)
	h2 := NewH()
	r.GET("/new", h2.Show)
	e := E{}
	r.GET("/embed-e", e.Show)
	var hh HH
	r.GET("/alias-var", hh.Show)
	a := &A{}
	r.GET("/a", a.Show)
	mount(v1, h)
	mount(v2, h2)
	reassign(r.Group("/re"), h)
	g := v1.Group("/g")
	g = g.Group("/api2")
	g.GET("/reassign", h.Show)

	// Not a gin router: the same method name on another type is no endpoint.
	cache := Cache{}
	cache.GET("/not-a-route", ping)

	n := 1
	br := r.Group("/branch")
	if n > 0 {
		br = br.Group("/a")
	} else {
		br = br.Group("/b")
	}
	br.GET("/x", ping)

	sw := r.Group("/switch")
	switch n {
	case 1:
		sw = sw.Group("/one")
	case 2:
		sw = sw.Group("/two")
	}
	sw.GET("/y", ping)

	varHandler := func(c *gin.Context) { ping(c) }
	r.GET("/varlit", varHandler)

	pkg := r.Group("/pkg")
	pkg.GET(routePath, func(c *gin.Context) {})

	r.GET("/b/pkgvar", pkgHandler)

	ei := r.Group("/elseif")
	if n > 0 {
		ei = ei.Group("/x")
	} else if n > 1 {
		ei = ei.Group("/y")
	}
	ei.GET("/z", ping)

	ne := r.Group("/nested")
	if n > 0 {
		ne = ne.Group("/b")
	} else {
		ne = ne.Group("/c")
		if n > 1 {
			ne = ne.Group("/d")
		}
	}
	ne.GET("/z", ping)

	ni := r.Group("/nestif")
	if n > 0 {
		ni = ni.Group("/b")
	} else {
		if n > 1 {
			ni = ni.Group("/d")
		}
	}
	ni.GET("/z", ping)

	blk := r.Group("/block")
	if n > 0 {
		blk = blk.Group("/b")
	} else {
		ping(nil)
		if n > 1 {
			blk = blk.Group("/c")
		} else {
			blk = blk.Group("/d")
		}
	}
	blk.GET("/z", ping)

	sd := r.Group("/switchdef")
	switch n {
	case 1:
		sd = sd.Group("/one")
	default:
		sd = sd.Group("/def")
	}
	sd.GET("/y", ping)

	g = r.Group("/s")
	if n > 0 {
		g = g.Group("/b")
	} else {
		g = g.Group("/c")
	}
	if n > 1 {
		g = g.Group("/d")
	}
	g.GET("/u", ping)

	fnm := h.Show
	r.GET("/fn3", fnm)

	ha := &A{}
	r.GET("/first-type", ha.Show)
	ha = &H{}
	r.GET("/second-type", ha.Show)

	as := []*A{a}
	r.GET("/index-slice", as[0].Show)
	m := map[string]*H{"x": h}
	r.GET("/index-map", m["x"].Show)
	var v any = h
	r.GET("/type-assert", v.(*H).Show)

	var bh func(*gin.Context)
	if n > 0 {
		bh = h.Show
	} else {
		bh = a.Show
	}
	r.GET("/branch-handler", bh)

	if n > 0 {
		bt := &A{}
		r.GET("/branch-type-a", bt.Show)
	} else {
		bt := &H{}
		r.GET("/branch-type-b", bt.Show)
	}

	hb := &A{}
	fnBefore := hb.Show
	r.GET("/before-reassign", fnBefore)
	hb = &H{}

	rp := "/path-before"
	r.GET(rp, func(c *gin.Context) {})
	rp = "/path-after"

	r.Run()
	extra(r, n)
	outerDeep(r.Group("/deep-a"), ping)
	outerDeep(r.Group("/deep-b"), auth)
	shadowCases(r.Group("/deep-c"), n)
	aliasGroup(r.Group("/alias-group"))
	aliasNotRouter(&Cache{})
	directForward(r.Group("/direct-a"), ping)
	directForward(r.Group("/direct-b"), auth)
	forwardThrough(r.Group("/fwd"), auth)
	leftForward(r.Group("/left-wrap"), ping)
	rightForward(r.Group("/right-wrap"), auth)
	forwardLookalike(&Cache{}, ping)
	r.Group("/a1").GET("/h", func(c *gin.Context) { ping(c) })
	r.Group("/a2").GET("/h", func(c *gin.Context) { auth(c) })
	r.GET("/factory", makeHandler())
	dotGin(r.Group("/dotpre"), ping)
	extraRegressions(r)
	crossCases(r)
	Install(v1, h)
	argumentRoutes(r)
}

func makeHandler() gin.HandlerFunc {
	return func(c *gin.Context) {}
}

func argumentRoutes(r *gin.Engine) {
	g := r.Group("/batch")
	g.Handle("PATCH", "/update", auth, ping)
	g.Match([]string{"GET", "POST"}, "/items", auth, ping)
}

func crossCases(r *gin.RouterGroup) {
	fromFactory := factory.New()
	r.GET("/factory-alias", fromFactory.Show)
	direct := &handler.Handler{}
	r.GET("/handler-direct", direct.Show)
	other := &ohandler.Handler{}
	r.GET("/other-handler", other.Show)
	unknown := factory.NewUnknown()
	r.GET("/unknown-return", unknown.Show)
	var absent *missing.Handler
	r.GET("/missing-handler", absent.Show)
	h := &hp.H{}
	h.Reg(r.Group("/two"), func(c *gin.Context) {})
	dot := factory.NewDot()
	r.GET("/dot-factory", dot.Show)
	ra := &hp.A{}
	ra.Reg(r.Group("/aa"), func(c *gin.Context) {})
	rb := &hp.B{}
	rb.Reg(r.Group("/bb"), func(c *gin.Context) {})
}
