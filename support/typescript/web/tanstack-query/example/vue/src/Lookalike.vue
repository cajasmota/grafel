<script setup lang="ts">
import { useQuery } from "./local";

const options = useQuery({ queryKey: ["lookalike"] });
</script>

<template>
  <div>{{ options }}</div>
</template>
