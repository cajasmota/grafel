package main

import "net/http"

func index(w http.ResponseWriter, r *http.Request) {}
func createItem(w http.ResponseWriter, r *http.Request) {}
func updateItem(w http.ResponseWriter, r *http.Request) {}
func patchItem(w http.ResponseWriter, r *http.Request) {}
func deleteItem(w http.ResponseWriter, r *http.Request) {}
func headItem(w http.ResponseWriter, r *http.Request) {}
func optionsItem(w http.ResponseWriter, r *http.Request) {}
func connectItem(w http.ResponseWriter, r *http.Request) {}
func traceItem(w http.ResponseWriter, r *http.Request) {}
func anyHandler(w http.ResponseWriter, r *http.Request) {}
func everything(w http.ResponseWriter, r *http.Request) {}
func methodHandler(w http.ResponseWriter, r *http.Request) {}
func methodPatch(w http.ResponseWriter, r *http.Request) {}
func listArticles(w http.ResponseWriter, r *http.Request) {}
func getArticle(w http.ResponseWriter, r *http.Request) {}
func updateArticle(w http.ResponseWriter, r *http.Request) {}
func deleteArticle(w http.ResponseWriter, r *http.Request) {}
func files(w http.ResponseWriter, r *http.Request) {}
func adminAccounts(w http.ResponseWriter, r *http.Request) {}
func adminUser(w http.ResponseWriter, r *http.Request) {}
func paginate(next http.Handler) http.Handler { return next }
