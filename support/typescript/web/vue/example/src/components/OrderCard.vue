<script setup lang="ts">
import { ref } from 'vue'
import { formatTotal } from '../util'

const count = ref(0)

function loadOrder() {
  return fetch('/api/orders/1')
}

function increment() {
  count.value = count.value + 1
  formatTotal(count.value)
}

loadOrder()
increment()
</script>

<template>
  <div @click="increment">{{ formatTotal(count) }}</div>
</template>

<style scoped>
.card { color: red; }
</style>
