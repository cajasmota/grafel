import { defineStore } from 'pinia'

export const useSharedA = defineStore('shared', {
  state: () => ({ a: 0 }),
  actions: {
    setA(v: number) {
      this.a = v
    },
  },
})
