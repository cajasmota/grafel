<script lang="ts">
import { defineComponent } from 'vue'
import OrderCard from './OrderCard.vue'
import { fetchOrders } from '../api/orders'

export default defineComponent({
  name: 'OrderList',
  components: { OrderCard },
  methods: {
    refresh() {
      return fetchOrders()
    },
  },
})
</script>

<template>
  <OrderCard />
</template>
