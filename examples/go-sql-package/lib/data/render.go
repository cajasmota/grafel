package data

import (
	"context"
	"text/template"

	"alerts/lib/data/lookup"
)

func (d Dao) Render(ctx context.Context) {
	_ = template.HTMLEscapeString("x")
	_, _ = d.DB.QueryContext(ctx, template.QUERY_COUNT)
}

func (d Dao) Lookup(ctx context.Context) {
	_, _ = d.DB.QueryContext(ctx, lookup.QUERY_COUNT)
}
