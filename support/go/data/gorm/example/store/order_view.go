package store

import "example.com/go-gorm/models"

type OrderView struct{ Orders []models.Order }
