package main

import "net/http"

func xHandler(w http.ResponseWriter, r *http.Request) {}
func createItem(w http.ResponseWriter, r *http.Request) {}
func showItem(w http.ResponseWriter, r *http.Request) {}
func plain(w http.ResponseWriter, r *http.Request) {}
func yHandler(w http.ResponseWriter, r *http.Request) {}
func zHandler(w http.ResponseWriter, r *http.Request) {}
func rooted(w http.ResponseWriter, r *http.Request) {}
func hostHandler(w http.ResponseWriter, r *http.Request) {}
func filesHandler(w http.ResponseWriter, r *http.Request) {}
func endHandler(w http.ResponseWriter, r *http.Request) {}
