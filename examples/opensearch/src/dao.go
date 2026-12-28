package data

import (
	"net/http"
	"strings"
)

const index = "orders"

type Dao struct {
	Domain string
	Index  string
}

func (d Dao) Find(q string) {
	idx := d.Index
	if idx == "" {
		idx = index
	}
	req, _ := http.NewRequest(http.MethodPost, d.Domain+"/"+idx+"/_search", strings.NewReader(q))
	_ = req
}

func (d Dao) Save(id string, b string) {
	idx := d.Index
	if idx == "" {
		idx = index
	}
	http.NewRequest(http.MethodPut, d.Domain+"/"+idx+"/_doc/"+id, strings.NewReader(b))
}

func (d Dao) Get(id string) {
	http.NewRequest(http.MethodGet, d.Domain+"/"+index+"/_doc/"+id, nil)
}

func (d Dao) Count() {
	http.NewRequest(http.MethodPost, d.Domain+"/"+index+"/_count", nil)
}

func (d Dao) Update(id string) {
	http.NewRequest(http.MethodPost, d.Domain+"/"+index+"/_update/"+id, nil)
}

func (d Dao) Bulk() {
	http.NewRequest(http.MethodPost, d.Domain+"/"+index+"/_bulk", nil)
}

func (d Dao) Unknown(id string) {
	http.NewRequest(http.MethodPost, d.Domain+"/"+id+"/_search", nil)
}

func (d Dao) Guest() {
	http.NewRequest(http.MethodPost, "http://localhost/Guest/_search", nil)
}

func (d Dao) Scroll() {
	http.NewRequest(http.MethodPost, "http://localhost/_search/scroll", nil)
}

func (d Dao) BulkNoIndex() {
	http.NewRequest(http.MethodPost, "http://localhost/_bulk", nil)
}

func (d Dao) Catalog() {
	http.NewRequest(http.MethodGet, d.Domain+"/catalog/_search", nil)
}
