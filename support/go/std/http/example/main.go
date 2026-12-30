package main

import (
	"net/http"

	"example.com/nethttpweb/mw"
)

type Cache struct{}

func (Cache) HandleFunc(path string, h http.HandlerFunc) {}

func main() {
	http.HandleFunc("/x", xHandler)
	http.HandleFunc("POST /items", createItem)

	mux := http.NewServeMux()
	mux.HandleFunc("GET /items/{id}", showItem)
	mux.HandleFunc("/plain", plain)
	handler := http.HandlerFunc(yHandler)
	mux.Handle("/y", handler)
	mux.Handle("/z", http.HandlerFunc(zHandler))
	mux.HandleFunc("GET /anon/{id}", func(w http.ResponseWriter, r *http.Request) {})
	mux.HandleFunc("/anonconv", http.HandlerFunc(func(w http.ResponseWriter, r *http.Request) {}))
	mux.HandleFunc("/mw", mw.Wrap(xHandler))
	mux.HandleFunc("GET example.com/host", hostHandler)
	mux.HandleFunc("example.com/host2", hostHandler)
	mux.HandleFunc("GET /files/{pathname...}", filesHandler)
	mux.HandleFunc("/end/{$}", endHandler)
	register(mux, xHandler)

	// Not a net/http mux: the same method name on another type is no endpoint.
	cache := Cache{}
	cache.HandleFunc("/not-a-route", xHandler)

	router := http.NewServeMux()
	router.HandleFunc("/rooted", rooted)
	http.Handle("/", router)

	http.ListenAndServe(":8080", mux)
}

func register(mux *http.ServeMux, h http.HandlerFunc) {
	mux.HandleFunc("/registered", h)
}
