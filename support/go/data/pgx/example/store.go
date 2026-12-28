package main

import (
	"context"
	"fmt"
	"net/http"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
	pgx4 "github.com/jackc/pgx/v4"
	pgx4pool "github.com/jackc/pgx/v4/pgxpool"
	"github.com/jackc/pgx/v5"
	"github.com/jackc/pgx/v5/pgxpool"
)

type Dao struct {
	DB *pgx.Conn
}

func (d Dao) Save(ctx context.Context) {
	stmt := `insert into billing.claim_log (id) select id from claim_audit`
	_, err := d.DB.Exec(ctx, stmt)
	_ = err
}

func ReadConst(conn *pgx.Conn, ctx context.Context) {
	_, _ = conn.Query(ctx, readSQL)
}

func ReadSchema(conn *pgx.Conn, ctx context.Context, schema string) {
	_, _ = conn.Query(ctx, "select * from " + schema + ".claim")
}

func ReadSprintf(conn *pgx.Conn, ctx context.Context, schema string) {
	_, _ = conn.Query(ctx, fmt.Sprintf("select * from %s.claim", schema))
}

func ReadTable(conn *pgx.Conn, ctx context.Context, table string) {
	_, _ = conn.Query(ctx, "select * from " + table)
}

func ReadFirst(conn *pgx.Conn, ctx context.Context) {
	stmt := "select * from claim_audit"
	stmt += " where id > 0"
	_, _ = conn.Query(ctx, stmt)
}

func ReadMutable(conn *pgx.Conn, ctx context.Context) {
	_, _ = conn.Query(ctx, mutableSQL)
}

func RowRead(conn *pgx.Conn, ctx context.Context) {
	_ = conn.QueryRow(ctx, "select * from billing.claim_log")
}

func PoolRow(pool *pgxpool.Pool, ctx context.Context) {
	_ = pool.QueryRow(ctx, "select * from claim")
}

func PoolExec(pool *pgxpool.Pool, ctx context.Context) {
	_, _ = pool.Exec(ctx, insertSQL)
}

func TypedPoolExec(pool *pgx.Pool, ctx context.Context) {
	_, _ = pool.Exec(ctx, "update billing.claim_log set id = 2")
}

func TxWrite(tx *pgx.Tx, ctx context.Context) {
	_, _ = tx.Exec(ctx, "update billing.claim_log set id = 3")
}

func V4Read(conn *pgx4.Conn, ctx context.Context) {
	_, _ = conn.Query(ctx, "select * from claim_audit")
}

func V4PoolRead(pool *pgx4pool.Pool, ctx context.Context) {
	_, _ = pool.Query(ctx, "select * from article")
}

type LocalStore struct{}

func (LocalStore) Query(ctx context.Context, s string) {}

func LocalQuery(s *LocalStore, ctx context.Context) {
	s.Query(ctx, "select * from local_table")
}

func URLQuery(req *http.Request) {
	_ = req.URL.Query()
}

func DynamoQuery(client *dynamodb.Client, input *dynamodb.QueryInput) {
	_, _ = client.Query(input)
}
