<script setup lang="ts">
import axios from 'axios'
import { requestClient } from '@/api'
import { api } from '../api'

function loadArticles() {
  return axios.get('/api/articles')
}

function createUser(body: { name: string }) {
  return requestClient.post('/api/users', body)
}

function findArticles() {
  return api.articles.find()
}

function updateArticle() {
  return axios({ url: '/api/articles/1', method: 'post' })
}

function upperGet() {
  return axios.GET('/api/upper')
}

function loadByUrl(url: string) {
  return axios.get(url)
}

class LookalikeStore {
  get(key: string) {
    return key
  }

  post(key: string) {
    return key
  }
}

function lookalike() {
  const store = new LookalikeStore()
  return store.get('/not-an-request')
}

loadArticles()
createUser({ name: 'a' })
findArticles()
updateArticle()
upperGet()
lookalike()
</script>

<template>
  <div />
</template>
