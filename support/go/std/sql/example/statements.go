package main

const readSQL = "select * from billing.claim_log"

const insertSQL = `insert into billing.claim_log (id) select id from claim_audit`

var mutableSQL = "select * from not_const_table"
