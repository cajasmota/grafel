package api

import "example.com/app/store"

type UsersHandler struct{ Store store.Store }

func (h *UsersHandler) List() { h.Store.List() }
