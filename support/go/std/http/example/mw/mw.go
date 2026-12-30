package mw

import "net/http"

func Wrap(h http.HandlerFunc) http.HandlerFunc { return http.NotFoundHandler() }
