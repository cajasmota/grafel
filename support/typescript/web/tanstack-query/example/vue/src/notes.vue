<script setup lang="ts">
import { useQuery } from "@tanstack/vue-query";

const { data } = useQuery({ queryKey: ["notes"], queryFn: () => Promise.resolve([]) });
</script>

<template>
  <div>{{ data }}</div>
</template>
