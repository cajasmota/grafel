import { defineStore } from 'pinia'
import { useCart } from './cart'

export const useCheckout = defineStore('checkout', () => {
  const cart = useCart()

  function pay() {
    cart.add('order')
  }

  return { pay }
})
