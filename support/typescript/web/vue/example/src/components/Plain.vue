<script setup>
function greet() {
  return fetch('/api/greet')
}

greet()
</script>

<template>
  <button @click="greet">greet</button>
</template>
