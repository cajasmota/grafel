package main

import (
	"context"
	"database/sql"
	"fmt"
	"net/http"

	"github.com/aws/aws-sdk-go-v2/service/dynamodb"
)

type Dao struct {
	DB *sql.DB
}

func (d Dao) Save() {
	stmt := `insert into billing.claim_log (id) select id from claim_audit`
	_, err := d.DB.Exec(stmt)
	_ = err
}

func ReadConst(db *sql.DB) {
	_, _ = db.Query(readSQL)
}

func ReadSchema(db *sql.DB, schema string) {
	_, _ = db.Query("select * from " + schema + ".claim")
}

func ReadSprintf(db *sql.DB, schema string) {
	_, _ = db.Query(fmt.Sprintf("select * from %s.claim", schema))
}

func ReadTable(db *sql.DB, table string) {
	_, _ = db.Query("select * from " + table)
}

func ReadFirst(db *sql.DB) {
	stmt := "select * from claim_audit"
	stmt += " where id > 0"
	_, _ = db.Query(stmt)
}

func ReadMutable(db *sql.DB) {
	_, _ = db.Query(mutableSQL)
}

func RowRead(db *sql.DB) {
	row := db.QueryRow("select * from article")
	_ = row
}

func ReadContext(db *sql.DB, ctx context.Context) {
	_, _ = db.QueryContext(ctx, "select * from billing.claim_log")
}

func RowContext(db *sql.DB, ctx context.Context) {
	row := db.QueryRowContext(ctx, "select * from claim")
	_ = row
}

func ExecContext(db *sql.DB, ctx context.Context) {
	_, _ = db.ExecContext(ctx, "delete from billing.claim_log where id = $1", 1)
}

func PrepareRead(db *sql.DB) {
	_, _ = db.Prepare("select * from claim_audit")
}

func PrepareWrite(db *sql.DB, ctx context.Context) {
	_, _ = db.PrepareContext(ctx, insertSQL)
}

func TxRead(tx *sql.Tx) {
	_, _ = tx.Query("select * from claim_audit")
}

func ConnWrite(conn *sql.Conn, ctx context.Context) {
	_, _ = conn.ExecContext(ctx, "update billing.claim_log set id = 2")
}

type LocalStore struct{}

func (LocalStore) Query(s string) {}

func LocalQuery(s *LocalStore) {
	s.Query("select * from local_table")
}

func URLQuery(req *http.Request) {
	_ = req.URL.Query()
}

func DynamoQuery(client *dynamodb.Client, input *dynamodb.QueryInput) {
	_, _ = client.Query(input)
}

func ReadEscaped(db *sql.DB) {
	_, _ = db.Query("select id\nfrom claim_escaped\nwhere id = 1")
}
