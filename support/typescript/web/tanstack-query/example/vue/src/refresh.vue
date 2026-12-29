<script setup lang="ts">
import { useQueryClient } from "@tanstack/vue-query";

const queryClient = useQueryClient();
queryClient.invalidateQueries({ queryKey: ["notes"] });
queryClient.invalidateQueries({ queryKey: ["notes", "pages"] });
queryClient.invalidateQueries({ queryKey: ["lookalike"] });
</script>

<template>
  <div>refresh</div>
</template>
