package data

import (
	"context"

	q "alerts/lib/queries"
)

func (d Dao) Aliased(ctx context.Context) {
	_, _ = d.DB.QueryContext(ctx, q.QUERY_LIST)
}

func (d Dao) Unknown(ctx context.Context, other Dao) {
	_, _ = d.DB.QueryContext(ctx, other.QUERY_LIST)
}
