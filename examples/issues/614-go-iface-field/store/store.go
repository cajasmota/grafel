package store

type Store interface{ List() []string }

type MemoryStore struct{}

func (m *MemoryStore) List() []string { return nil }
