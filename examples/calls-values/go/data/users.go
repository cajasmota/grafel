package data

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
)

type UsersDao struct {
	Client    *dynamodb.Client
	TableName string
}

func Read(ctx context.Context, dao UsersDao) {
	var input = &dynamodb.GetItemInput{TableName: aws.String(dao.TableName)}
	dao.Client.GetItem(ctx, input)
}

func Write(ctx context.Context, dao UsersDao) {
	dao.Client.PutItem(ctx, &dynamodb.PutItemInput{TableName: &dao.TableName})
}

func (dao UsersDao) FindUser(ctx context.Context) {
	input := &dynamodb.GetItemInput{TableName: aws.String(dao.TableName)}
	dao.Client.GetItemWithContext(ctx, input)
}

func (dao UsersDao) UpdateUser(ctx context.Context) {
	input := &dynamodb.UpdateItemInput{TableName: &dao.TableName}
	dao.Client.UpdateItemWithContext(ctx, input)
}

type NestedRepo struct {
	cfg UsersDao
}

var nested *NestedRepo

func init() {
	nested = &NestedRepo{cfg: UsersDao{Client: nil, TableName: "QAQueue"}}
}

func (r NestedRepo) FindNested(ctx context.Context) {
	input := &dynamodb.GetItemInput{TableName: aws.String(r.cfg.TableName)}
	r.cfg.Client.GetItemWithContext(ctx, input)
}
