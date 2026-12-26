package store

import (
	"context"
	"os"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb/types"
)

var TableName string

var db *dynamodb.Client

func init() {
	TableName = os.Getenv("TABLE_NAME")
}

// s4: a variable of the package, set in init() in the same file.
func Get(ctx context.Context) {
	db.GetItem(ctx, &dynamodb.GetItemInput{TableName: aws.String(TableName)})
}

// s11a: the input is filled by later statements.
func Both(ctx context.Context) {
	twi := &dynamodb.TransactWriteItemsInput{}
	twi.TransactItems = append(twi.TransactItems, types.TransactWriteItem{Put: &types.Put{TableName: aws.String(TableName)}})
	db.TransactWriteItems(ctx, twi)
}

// s11b: a map of requests with the variable as the key.
func Many(ctx context.Context, w []types.WriteRequest) {
	items := map[string][]types.WriteRequest{}
	items[TableName] = w
	db.BatchWriteItem(ctx, &dynamodb.BatchWriteItemInput{RequestItems: items})
}

// s6: one of two known values gives a link to each.
func Audit(ctx context.Context, stage string) {
	var table string
	if stage == "x" {
		table = "audit-a"
	} else {
		table = "audit-b"
	}
	db.Scan(ctx, &dynamodb.ScanInput{TableName: aws.String(table)})
}
