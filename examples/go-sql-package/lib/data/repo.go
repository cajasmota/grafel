package data

import (
	"context"
	"database/sql"

	"alerts/lib/queries"
)

type Dao struct {
	DB *sql.DB
}

func (d Dao) Count(ctx context.Context) (int, error) {
	var n int
	err := d.DB.QueryRowContext(ctx, queries.QUERY_COUNT, 1).Scan(&n)
	return n, err
}

func (d Dao) List(ctx context.Context) {
	_, _ = d.DB.QueryContext(ctx, queries.QUERY_LIST)
}

func (d Dao) Sent(ctx context.Context) {
	_, _ = d.DB.QueryContext(ctx, queries.QUERY_VAR)
}

func (d Dao) Set(ctx context.Context) {
	_, _ = d.DB.QueryContext(ctx, queries.QUERY_SET)
}
