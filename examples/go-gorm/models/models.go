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
