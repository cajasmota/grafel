package store

import (
	"example.com/go-gorm/common"
	"example.com/go-gorm/models"
	"gorm.io/gorm"
)

type Note struct { Text string }

type Store struct {
	db      *gorm.DB
	current models.FavoriteModel
}

func New(db *gorm.DB) *Store { return &Store{db: db} }

func LoadArticle(id uint) (models.ArticleModel, error) {
	db := common.GetDB()
	var a models.ArticleModel
	err := db.Where("id = ?", id).Preload("Title").First(&a, id).Error
	return a, err
}

func ListFavorites(db *gorm.DB) ([]models.FavoriteModel, error) {
	var fs []models.FavoriteModel
	err := db.Find(&fs).Error
	return fs, err
}

func SaveFavorite(f *models.FavoriteModel) error {
	db := common.GetDB()
	return db.Save(f).Error
}

func CreateArticle(a *models.ArticleModel) error {
	db := common.GetDB()
	tx := db.Begin()
	if err := tx.Create(a).Error; err != nil {
		tx.Rollback()
		return err
	}
	return tx.Commit().Error
}

func UpdateFavorite(s *Store, f *models.FavoriteModel) error {
	return s.db.Model(&models.FavoriteModel{}).Where("id = ?", f.ID).Updates(f).Error
}

func RenameFavorite(s *Store) error {
	return s.db.Model(&models.FavoriteModel{}).Update("id", 1).Error
}

func DeleteFavorite(db *gorm.DB) error {
	return db.Delete(&models.FavoriteModel{}).Error
}

func CountFavorites(s *Store) (int64, error) {
	var n int64
	err := s.db.Model(&models.FavoriteModel{}).Where("article_id = ?", 1).Count(&n).Error
	return n, err
}

func ListPosts(s *Store) ([]models.Post, error) {
	var ps []models.Post
	err := s.db.Model(&models.Post{}).Joins("LEFT JOIN articles").Scan(&ps).Error
	return ps, err
}

func TakeCurrent(s *Store) error {
	return s.db.Take(&s.current).Error
}

func LastFavorite(db *gorm.DB, f *models.FavoriteModel) error {
	return db.Last(f).Error
}

func SaveAny(data interface{}) error {
	db := common.GetDB()
	return db.Save(data).Error
}

func SaveNote(db *gorm.DB, n *Note) error {
	return db.Save(n).Error
}

func AddTag(db *gorm.DB, a *models.Article, t *models.Tag) error {
	return db.Model(a).Association("Tags").Append(t).Error
}

func ReplaceTags(db *gorm.DB, a *models.Article, tags []models.Tag) error {
	return db.Model(a).Association("Tags").Replace(&tags).Error
}

func RemoveFavorite(db *gorm.DB, a *models.Article, usr *models.User) error {
	return db.Model(a).Association("Favorites").Delete(usr).Error
}

func AddComment(db *gorm.DB, a *models.Article, c *models.Comment) error {
	return db.Model(a).Association("Comments").Append(c).Error
}

func AddFollower(db *gorm.DB, u *models.User, f *models.Follow) error {
	return db.Model(u).Association("Followers").Append(f).Error
}

func ListArticleTags(db *gorm.DB, a *models.Article) ([]models.Tag, error) {
	var ts []models.Tag
	err := db.Model(a).Association("Tags").Find(&ts).Error
	return ts, err
}

func CountArticleTags(db *gorm.DB, a *models.Article) (int64, error) {
	var n int64
	err := db.Model(a).Association("Tags").Count().Error
	return n, err
}

func MissingAssociation(db *gorm.DB, a *models.Article, t *models.Tag) error {
	return db.Model(a).Association("Missing").Append(t).Error
}

func VariableAssociation(db *gorm.DB, a *models.Article, name string, usr *models.User) error {
	return db.Model(a).Association(name).Delete(usr).Error
}
