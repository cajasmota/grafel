package main

func (s *XSrv) Routes() {
	s.r.GET("/z", ping)
}

func (s *CrossNonSrv) Routes() {
	s.c.GET("/cross-guess", ping)
	g := s.c
	g.GET("/cross-alias", ping)
}
