package factory

import (
	h "example.com/echoweb/handler"
	. "example.com/echoweb/otherhandler"
)

func New() *h.Handler { return &h.Handler{} }

func NewUnknown() any { return nil }

func NewDot() *Handler { return &Handler{} }
