<script setup lang="ts">
import { ref } from 'vue'
import OrderCard from './OrderCard.vue'
import OrderSummary from './OrderSummary.vue'
import Plain from './Plain.vue'
import CardAlias from './OrderList.vue'

const open = ref(false)
const row = ref(0)

function save(n: number) {
  return n
}

function reset(n: number) {
  return n
}

function toggle() {
  open.value = !open.value
}

function swap() {
  return 1
}

function ping() {
  return 2
}
</script>

<template>
  <div>
    <OrderCard @click="save" />
    <order-summary @click="reset(row)" />
    <Plain @click="() => toggle()" />
    <CardAlias v-on:click="swap" />
    <OrderCard @click="open = true" />
    <component :is="row" />
    <MissingWidget />
    <button v-on:click="ping">ok</button>
  </div>
</template>
