<script setup lang="ts">
definePageMeta({ name: 'article', title: 'Article' })

const { data } = await useAsyncData(() => $fetch('/api/articles'))
const direct = await $fetch('/api/direct')
const fetched = await useFetch('/api/two')
const url = someUrl
const guessed = await $fetch(url)
const alsoGuessed = await useFetch(url)
</script>

<template>
  <div>article</div>
</template>
