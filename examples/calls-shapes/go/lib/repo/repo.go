package repo

import (
	"context"

	"github.com/aws/aws-sdk-go/service/dynamodb"
)

type CompanyRepository struct {
	db        *dynamodb.DynamoDB
	tableName string
}

func NewCompanyRepository(db *dynamodb.DynamoDB, tableName string) *CompanyRepository {
	return &CompanyRepository{db: db, tableName: tableName}
}

// s1: a library folder with its own go.mod.
func (r *CompanyRepository) Save(ctx context.Context) {
	r.db.PutItemWithContext(ctx, &dynamodb.PutItemInput{TableName: &r.tableName})
}
