import { defineStore } from 'pinia'

export const useCart = defineStore('cart', {
  state: () => ({ items: [] as string[] }),
  getters: {
    total(): number {
      return this.items.length
    },
  },
  actions: {
    async add(x: string) {
      this.items.push(x)
    },
  },
})
