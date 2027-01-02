package models

import "gorm.io/gorm"

type ArticleModel struct {
	gorm.Model
	Slug  string `gorm:"uniqueIndex"`
	Title string
}

type User struct {
	gorm.Model
	Username  string
	Followers []Follow  `gorm:"foreignkey:FollowingID"`
	Favorites []Article `gorm:"many2many:favorites;"`
}

type Article struct {
	gorm.Model
	Title     string
	Comments  []Comment
	Favorites []User `gorm:"many2many:favorites;"`
	Tags      []Tag  `gorm:"many2many:article_tags;association_autocreate:false"`
}

type Comment struct {
	gorm.Model
	Body string
}

type Tag struct {
	gorm.Model
	Articles []Article `gorm:"many2many:article_tags;"`
}

type Follow struct {
	gorm.Model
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
type Category struct {
	gorm.Model
	Self *Category
}
type Address struct{ gorm.Model }
type Person struct{ gorm.Model }

// No gorm.Model: not a table, so no MAPS_TO link may appear for it.
type Plain struct{ Name string }
