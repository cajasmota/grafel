// Package store reads and writes the orders table named by ORDERS_TABLE.
package store

import (
	"context"
	"os"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

type Store struct {
	db    *dynamodb.Client
	table string
}

func New(cfg aws.Config) *Store {
	return &Store{db: dynamodb.NewFromConfig(cfg), table: os.Getenv("ORDERS_TABLE")}
}

func key(id string) map[string]types.AttributeValue {
	return map[string]types.AttributeValue{"orderId": &types.AttributeValueMemberS{Value: id}}
}

func (s *Store) Put(ctx context.Context, id, customer string) error {
	item := key(id)
	item["customerId"] = &types.AttributeValueMemberS{Value: customer}
	_, err := s.db.PutItem(ctx, &dynamodb.PutItemInput{TableName: &s.table, Item: item})
	return err
}

func (s *Store) Get(ctx context.Context, id string) (map[string]types.AttributeValue, error) {
	out, err := s.db.GetItem(ctx, &dynamodb.GetItemInput{TableName: &s.table, Key: key(id)})
	if err != nil {
		return nil, err
	}
	return out.Item, nil
}

func (s *Store) CountByCustomer(ctx context.Context, index, customer string) (int32, error) {
	out, err := s.db.Query(ctx, &dynamodb.QueryInput{
		TableName:              &s.table,
		IndexName:              &index,
		KeyConditionExpression: aws.String("customerId = :c"),
		ExpressionAttributeValues: map[string]types.AttributeValue{
			":c": &types.AttributeValueMemberS{Value: customer},
		},
	})
	if err != nil {
		return 0, err
	}
	return out.Count, nil
}

func (s *Store) SetStatus(ctx context.Context, id, status string) error {
	_, err := s.db.UpdateItem(ctx, &dynamodb.UpdateItemInput{
		TableName:                &s.table,
		Key:                      key(id),
		UpdateExpression:         aws.String("SET #s = :s"),
		ExpressionAttributeNames: map[string]string{"#s": "status"},
		ExpressionAttributeValues: map[string]types.AttributeValue{
			":s": &types.AttributeValueMemberS{Value: status},
		},
	})
	return err
}

func (s *Store) Count(ctx context.Context) (int32, error) {
	out, err := s.db.Scan(ctx, &dynamodb.ScanInput{TableName: &s.table, Select: types.SelectCount})
	if err != nil {
		return 0, err
	}
	return out.Count, nil
}
