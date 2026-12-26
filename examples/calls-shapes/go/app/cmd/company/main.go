package main

import (
	"context"
	"os"

	"github.com/aws/aws-lambda-go/lambda"

	"example.com/app/internal/data"
	"example.com/app/internal/store"
	"example.com/lib/repo"
)

func handle(ctx context.Context) {
	r := repo.NewCompanyRepository(nil, os.Getenv("TABLE_NAME"))
	r.Save(ctx)
	store.Get(ctx)
	store.Both(ctx)
	store.Many(ctx, nil)
	store.Audit(ctx, "x")
	data.TableName = os.Getenv("TABLE_NAME")
	data.Other = find(ctx)
	data.Query(ctx)
	data.Lookup(ctx)
	data.Purge(ctx, find(ctx))
	var out data.OutputModel
	data.Export(ctx, out)
}

func find(ctx context.Context) string { return ctx.Value("t").(string) }

func main() { lambda.Start(handle) }
