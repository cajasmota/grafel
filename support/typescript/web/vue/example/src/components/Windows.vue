<template>
  <div>win</div>
</template>

<script setup lang="ts">
function winFetch() {
  return fetch('/api/windows')
}

winFetch()
</script>
