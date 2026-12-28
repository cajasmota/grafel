<script setup lang="ts">
import { storeToRefs } from 'pinia'
import { useCart } from '../stores/cart'
import { useList } from '../stores/list'
import { useCheckout } from '../stores/checkout'
import { useSharedA } from '../stores/storeA'
import { useSharedB } from '../stores/storeB'

const cart = useCart()
cart.add('apple')
const { items } = storeToRefs(useCart())

const list = useList()
list.add('pear')
list.secret()
const { add } = useCart()
add('plum')

const checkout = useCheckout()
checkout.pay()

const first = useSharedA()
first.setA(1)
const second = useSharedB()
second.setB(2)
</script>

<template>
  <div>{{ items }}</div>
</template>
