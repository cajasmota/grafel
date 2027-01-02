package models

import (
	"database/sql"
	"time"

	"example.com/go-gorm/customers"
	"gorm.io/gorm"
)

type Order struct {
	gorm.Model
	Address
	CustomerID uint
	Customer   *customers.Customer
	Category   Category
	Tags       []*Tag `gorm:"many2many:order_tags;"`
	Children   []Order
	Related    []*Order
	Billing    Address     `gorm:"embedded;embeddedPrefix:billing_"`
	Ignored    *Category   `gorm:"-"`
	IgnoredAll *Category   `gorm:"-:all"`
	NoMigrate  *Person     `gorm:"-:migration"`
	hidden     *Category
	Price      Price
	PlacedAt   time.Time
	Discount   sql.NullInt64
	Receipt    *Receipt  `gorm:"polymorphic:Owner;"`
	Parcels    []*Parcel `gorm:"polymorphic:Owner;"`
}

type Price struct{ Cents uint }

type Receipt struct {
	gorm.Model
	OwnerID   uint
	OwnerType string
}

type Parcel struct {
	gorm.Model
	OwnerID   uint
	OwnerType string
}
