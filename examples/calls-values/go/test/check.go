package test

import (
	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
)

func check(client *dynamodb.Client) {
	client.GetItem(nil, &dynamodb.GetItemInput{TableName: aws.String("ClosedMonths")})
}
