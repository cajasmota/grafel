<script setup lang="ts">
import { useInfiniteQuery } from "@tanstack/vue-query";

const { data: pages } = useInfiniteQuery({ queryKey: ["notes", "pages"], queryFn: () => Promise.resolve([]) });
</script>

<template>
  <div>{{ pages }}</div>
</template>
