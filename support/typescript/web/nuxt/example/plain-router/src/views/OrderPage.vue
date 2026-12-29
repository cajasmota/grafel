<script setup lang="ts">
definePageMeta({ name: 'NotNuxt', title: 'Wrong' })
const data = await $fetch('/api/not-nuxt')
</script>

<template>
  <div>vue router page</div>
</template>
