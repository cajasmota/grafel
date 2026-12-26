package main

import (
	"context"

	"github.com/aws/aws-sdk-go-v2/aws"
	"github.com/aws/aws-sdk-go-v2/service/lambda"
	"github.com/aws/aws-sdk-go-v2/service/s3"
)

func invokeLambda(name string, client *lambda.Client) {
	input := &lambda.InvokeInput{FunctionName: aws.String(name)}
	client.Invoke(context.TODO(), input)
}

func callInvoke(client *lambda.Client) {
	invokeLambda("InvokeLambdaConst", client)
}

type Store struct {
	client *s3.Client
	bucket string
}

func (s *Store) headParam(ctx context.Context, bucket string) {
	s.client.HeadObject(ctx, &s3.HeadObjectInput{Bucket: aws.String(bucket)})
}

func (s *Store) headField(ctx context.Context) {
	s.client.HeadObject(ctx, &s3.HeadObjectInput{Bucket: aws.String(s.bucket)})
}

func (s *Store) copyParam(ctx context.Context, bucket string) {
	s.client.CopyObject(ctx, &s3.CopyObjectInput{Bucket: aws.String(bucket), Key: aws.String("k")})
}

func (s *Store) copyField(ctx context.Context) {
	s.client.CopyObject(ctx, &s3.CopyObjectInput{Bucket: aws.String(s.bucket), Key: aws.String("k")})
}

func callStore(ctx context.Context, client *s3.Client) {
	s := &Store{client: client, bucket: "FieldBucketName"}
	s.headParam(ctx, "ParamBucketName")
	s.headField(ctx)
	s.copyParam(ctx, "CopyParamBucketName")
	s.copyField(ctx)
}
