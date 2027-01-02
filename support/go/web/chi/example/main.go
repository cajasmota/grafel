package main

import (
	"net/http"

	"github.com/go-chi/chi/v5"
)

type Cache struct{}

func (Cache) Get(path string, h http.HandlerFunc) {}

type RG = chi.Router

type holder struct{ r chi.Router }

func main() {
	r := chi.NewRouter()
	r.Get("/", index)
	r.Post("/items", createItem)
	r.Put("/items/{id}", updateItem)
	r.Patch("/items/{id}", patchItem)
	r.Delete("/items/{id}", deleteItem)
	r.Head("/head", headItem)
	r.Options("/options", optionsItem)
	r.Connect("/connect", connectItem)
	r.Trace("/trace", traceItem)
	r.Handle("/any", anyHandler)
	r.HandleFunc("/everything", everything)
	r.HandleFunc("GET /method", methodHandler)
	r.Handle("PATCH /method-patch", methodPatch)

	r.Route("/articles", func(r chi.Router) {
		r.Get("/", listArticles)
		r.With(paginate).Get("/{id}", getArticle)
		r.Route("/{articleID}", func(r chi.Router) {
			r.Get("/", getArticle)
			r.Put("/", updateArticle)
			r.Delete("/", deleteArticle)
		})
	})

	r.Mount("/admin", adminRouter())
	r.Mount("/users", usersResource{}.Routes())
	r.With(paginate).Get("/with", getArticle)
	r.Group(func(r chi.Router) {
		r.Get("/group", listArticles)
	})
	r.Get("/files/*", files)
	h := holder{r: r}
	h.r.Get("/field", index)
	r.Get("/anon", func(w http.ResponseWriter, r *http.Request) {})
	register(r)
	mountWithHandler(r, index)
	aliasGroup(r)

	// Not a chi router: the same method name on another type is no endpoint.
	cache := Cache{}
	cache.Get("/not-a-route", index)

	orderRoutes(r)
	http.ListenAndServe(":3333", r)
}

func register(r chi.Router) {
	r.Get("/registered", index)
}

func aliasGroup(r RG) {
	r.Get("/alias", index)
}

func mountWithHandler(r chi.Router, h http.HandlerFunc) {
	r.Get("/forwarded", h)
}

func orphan(r chi.Router) {
	r.Get("/orphan", index)
}

func adminRouter() chi.Router {
	r := chi.NewRouter()
	r.Get("/", func(w http.ResponseWriter, r *http.Request) {})
	r.Get("/accounts", adminAccounts)
	r.Get("/users/{userId}", adminUser)
	r.MethodFunc(http.MethodDelete, "/drafts", adminAccounts)
	return r
}

func orderRoutes(r chi.Router) {
	r.Method("DELETE", "/orders/{id}", http.HandlerFunc(deleteOrder))
	r.Route("/orders", func(r chi.Router) {
		r.Group(func(r chi.Router) {
			r.MethodFunc(http.MethodDelete, "/drafts/{id}", deleteItem)
		})
	})
}

func deleteOrder(w http.ResponseWriter, r *http.Request) {}
