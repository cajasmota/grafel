package repository

import (
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
)

type Client interface {
	GetItem(input *dynamodb.GetItemInput)
}

type FaxRepository struct {
	client    Client
	tableName string
}

func NewFaxRepository(c Client, tableName string) *FaxRepository {
	return &FaxRepository{client: c, tableName: tableName}
}

func (r *FaxRepository) Find() {
	input := &dynamodb.GetItemInput{TableName: aws.String(r.tableName)}
	r.client.GetItem(input)
}
