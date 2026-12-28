<script lang="ts">
import { defineComponent } from 'vue'

export default defineComponent({ name: 'OrderSummary' })
</script>
<script setup lang="ts">
import { formatTotal } from '../util'

function summarize(n: number) {
  return formatTotal(n)
}

summarize(2)
</script>

<template>
  <p>{{ summarize(2) }}</p>
</template>
