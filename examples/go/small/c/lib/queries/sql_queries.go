package queries

const QUERY_COUNT = `SELECT COUNT(*) FROM alerts.recipients r WHERE r.id = $1`

const QUERY_LIST = "select id from alerts.mails"

var QUERY_VAR = "select * from alerts.sent_mails"

var QUERY_SET string

func init() {
	QUERY_SET = "select * from alerts.never_read"
}
