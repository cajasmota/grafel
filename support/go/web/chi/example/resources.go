package main

import (
	"net/http"

	"github.com/go-chi/chi/v5"
)

type usersResource struct{}

func (rs usersResource) Routes() chi.Router {
	r := chi.NewRouter()
	r.Get("/", rs.List)
	r.Post("/", rs.Create)
	r.Route("/{id}", func(r chi.Router) {
		r.Get("/", rs.Get)
		r.Put("/", rs.Update)
		r.Delete("/", rs.Delete)
	})
	return r
}

func (rs usersResource) List(w http.ResponseWriter, r *http.Request)   {}
func (rs usersResource) Create(w http.ResponseWriter, r *http.Request) {}
func (rs usersResource) Get(w http.ResponseWriter, r *http.Request)    {}
func (rs usersResource) Update(w http.ResponseWriter, r *http.Request) {}
func (rs usersResource) Delete(w http.ResponseWriter, r *http.Request) {}
