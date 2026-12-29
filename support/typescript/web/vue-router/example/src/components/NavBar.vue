<script setup lang="ts">
const title = 'Orders'
</script>

<template>
  <nav>
    <RouterLink :to="{ name: 'order' }">Order</RouterLink>
    <router-link to="/">Home</router-link>
    <RouterLink :to="{ name: 'duplicate' }">Not resolved</RouterLink>
  </nav>
</template>
