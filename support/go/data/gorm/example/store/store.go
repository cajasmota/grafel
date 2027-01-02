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

type User struct{ ID int }

func (User) TableName() string { return "people" }

func SaveUser(db *gorm.DB) {
	var u User
	db.Where("id=1").First(&u)
	db.Create(&u)
}

func CountTable(db *gorm.DB, n *int64) error {
	return db.Table("raw1").Count(n).Error
}

func UpdateTable(db *gorm.DB, updates map[string]any) error {
	query := db.Table("raw1").Where("id = ?", 1)
	return query.Updates(updates).Error
}

func ScanRaw(db *gorm.DB, result *User) error {
	return db.Raw("select * from raw2").Scan(result).Error
}

func ExecRaw(db *gorm.DB) error {
	return db.Exec("update raw3 set id = 2").Error
}

func DeleteInTransaction(db *gorm.DB) error {
	return db.Transaction(func(tx *gorm.DB) error {
		return tx.Delete(&User{}, 1).Error
	})
}

func UnknownText(db *gorm.DB, name string, sql string, result *User) {
	db.Table(name).First(result)
	db.Raw(sql).Scan(result)
	db.Exec(sql)
}

type LocalQuery struct{}

func (q LocalQuery) Table(name string) LocalQuery { return q }
func (LocalQuery) Count(n *int64)                 {}

func CountLocal(q LocalQuery, n *int64) {
	q.Table("not_a_gorm_table").Count(n)
}

type Unused struct{ ID int }

func (Unused) TableName() string { return "unused_table" }

type Job struct{ ID int }

func (*Job) TableName() string { return "jobs" }

func (e *Job) Update(tx *gorm.DB, id int) error {
	return tx.Table(e.TableName()).Where(id).Updates(&e).Error
}

func (e *Job) DeleteUsers(tx *gorm.DB) error {
	return tx.Table(e.TableName()).Delete(&User{}).Error
}

func Aliases(db *gorm.DB, out *[]User) {
	db.Table("aliased AS a").Find(out)
	db.Table("short s").Find(out)
	db.Table("information_schema.`COLUMNS`").Find(out)
	db.Table("(?) AS sub", db.Model(&User{})).Find(out)
}
