package repo

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

type Orders struct {
	db    *dynamodb.Client
	table string
}

func NewOrders(db *dynamodb.Client, table string) *Orders {
	return &Orders{db: db, table: table}
}

// case 2: the name comes through a struct filled from tags.
func (o *Orders) Put(ctx context.Context) {
	o.db.PutItem(ctx, &dynamodb.PutItemInput{TableName: aws.String(o.table)})
}

// case 7: a batch form, the table name is a key.
func (o *Orders) PutAll(ctx context.Context, items []types.WriteRequest) {
	o.db.BatchWriteItem(ctx, &dynamodb.BatchWriteItemInput{RequestItems: map[string][]types.WriteRequest{o.table: items}})
}

// case 4: a fixed name that CDK does not make.
func (o *Orders) Partner(ctx context.Context) {
	o.db.GetItem(ctx, &dynamodb.GetItemInput{TableName: aws.String("partners")})
}
