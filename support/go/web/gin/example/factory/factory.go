package factory

import (
	h "example.com/ginweb/handler"
	. "example.com/ginweb/otherhandler"
)

func New() *h.Handler { return &h.Handler{} }

func NewUnknown() any { return nil }

func NewDot() *Handler { return &Handler{} }
