package models

import "gorm.io/gorm"

type ArticleModel struct {
	gorm.Model
	Slug  string `gorm:"uniqueIndex"`
	Title string
}

type FavoriteModel struct {
	ID        uint `gorm:"primaryKey"`
	ArticleID uint
}

type Post struct {
	gorm.Model
	Title string
}

func (Post) TableName() string { return "articles" }

// Table names by GORM's plural rules: -ta and -ia words stay, -ss and -y take -es and -ies.
type Data struct{ gorm.Model }
type Media struct{ gorm.Model }
type Category struct{ gorm.Model }
type Address struct{ gorm.Model }
type Person struct{ gorm.Model }

// No gorm.Model: not a table, so no MAPS_TO link may appear for it.
type Plain struct{ Name string }
