package data

import (
	"context"

	"alerts/lib/template"
)

func (d Dao) Tpl(ctx context.Context) {
	_, _ = d.DB.QueryContext(ctx, template.QUERY_COUNT)
}
