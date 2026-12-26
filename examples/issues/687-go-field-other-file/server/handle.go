package server

func (s *Server) Handle() {
	s.db.Save()
}
